create extension if not exists pg_cron;
create extension if not exists pg_net;

-- one row per phone that asked for reminders
create table public.reminders (
  endpoint text primary key check (length(endpoint) <= 1000 and endpoint ~ '^https://(fcm\.googleapis\.com|[a-z0-9.-]+\.push\.apple\.com|[a-z0-9.-]+\.push\.services\.mozilla\.com|[a-z0-9.-]+\.notify\.windows\.com)/'),
  user_id uuid not null default auth.uid() references public.profiles(id) on delete cascade,
  p256dh text not null check (length(p256dh) <= 200),
  auth text not null check (length(auth) <= 100),
  tz text not null check (length(tz) <= 64),
  at time not null,
  days jsonb not null default '{}' check (jsonb_typeof(days) = 'object' and length(days::text) <= 1000),
  last_sent date,
  updated_at timestamptz not null default now()
);
create index reminders_user on public.reminders (user_id);
alter table public.reminders enable row level security;
revoke all on public.reminders from anon, authenticated;
grant select, delete on public.reminders to authenticated;
grant insert (endpoint, p256dh, auth, tz, at, days), update (endpoint, p256dh, auth, tz, at, days) on public.reminders to authenticated;
create policy "own reminders" on public.reminders for all to authenticated
  using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));

-- a time zone the database does not know would break the check for everyone, so refuse it here
create function public.reminder_check() returns trigger language plpgsql set search_path = '' as $$
begin
  perform now() at time zone new.tz;
  if tg_op = 'UPDATE' and new.at is distinct from old.at then new.last_sent := null; end if;
  new.updated_at := now();
  return new;
end $$;
revoke all on function public.reminder_check() from public, anon, authenticated;
create trigger reminder_check before insert or update of tz, at, days on public.reminders for each row execute function public.reminder_check();

-- who should get a reminder now: a training day, within 30 minutes of the time, not sent today, nothing logged today
create function public.reminders_due() returns setof public.reminders language sql stable security definer set search_path = '' as $$
  select r.* from public.reminders r cross join lateral (select now() at time zone r.tz as l) t
  where (r.last_sent is null or r.last_sent < t.l::date)
    and extract(epoch from t.l::time - r.at) between 0 and 1799
    and r.days ? ((extract(isodow from t.l)::int - 1)::text)
    and not exists (select 1 from public.workouts w where w.user_id = r.user_id and w.logged_at >= (t.l::date)::timestamp at time zone r.tz);
$$;
-- marks them as sent in the same step, so nobody is reminded twice
create function public.reminders_claim() returns table (endpoint text, p256dh text, auth text, title text) language sql security definer set search_path = '' as $$
  update public.reminders r set last_sent = (now() at time zone r.tz)::date
  from (select d.endpoint from public.reminders_due() d limit 500) d
  where r.endpoint = d.endpoint and (r.last_sent is null or r.last_sent < (now() at time zone r.tz)::date)
  returning r.endpoint, r.p256dh, r.auth, r.days ->> ((extract(isodow from now() at time zone r.tz)::int - 1)::text);
$$;
revoke all on function public.reminders_due() from public, anon, authenticated;
revoke all on function public.reminders_claim() from public, anon, authenticated;
grant execute on function public.reminders_claim() to service_role;

-- the key pair that signs notifications; made by the function itself, never readable from the app
create table public.push_keys (id int primary key default 1 check (id = 1), public_key text not null, private_key text not null);
alter table public.push_keys enable row level security;
revoke all on public.push_keys from anon, authenticated;
grant select, insert on public.push_keys to service_role;
grant select, delete on public.reminders to service_role;

-- every 5 minutes, and only when someone is actually due
select cron.schedule('workout-reminders', '*/5 * * * *', $$select net.http_post(url := 'https://vbzvwvtgdbpndrowrwsh.supabase.co/functions/v1/remind', body := '{}'::jsonb) where exists (select 1 from public.reminders_due())$$);
-- keep the job history small
select cron.schedule('trim-cron-history', '17 3 * * *', $$delete from cron.job_run_details where end_time < now() - interval '3 days'$$);
