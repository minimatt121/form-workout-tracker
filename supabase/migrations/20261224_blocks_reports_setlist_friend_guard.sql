-- 1. Per-set details sync between devices
alter table public.workouts add column set_list jsonb check (set_list is null or jsonb_typeof(set_list) = 'array');

-- 2. The person accepting a request may only change its status (they could rewrite the sender before)
revoke update on public.friendships from authenticated, anon;
grant update (status) on public.friendships to authenticated;
revoke truncate, references, trigger on all tables in schema public from authenticated, anon;

-- 3. Block
create table public.blocks (
  blocker uuid not null references public.profiles(id) on delete cascade,
  blocked uuid not null references public.profiles(id) on delete cascade,
  created_at timestamptz not null default now(),
  primary key (blocker, blocked),
  check (blocker <> blocked)
);
create index blocks_blocked on public.blocks (blocked);
alter table public.blocks enable row level security;
revoke all on public.blocks from anon, authenticated;
grant select, insert, delete on public.blocks to authenticated;
create policy "see own blocks" on public.blocks for select to authenticated using (blocker = (select auth.uid()));
create policy "block someone" on public.blocks for insert to authenticated with check (blocker = (select auth.uid()));
create policy "unblock" on public.blocks for delete to authenticated using (blocker = (select auth.uid()));

create function private.is_blocked(other uuid) returns boolean
language sql stable security definer set search_path to '' as $$
  select exists (select 1 from public.blocks b
    where (b.blocker = (select auth.uid()) and b.blocked = other) or (b.blocker = other and b.blocked = (select auth.uid())));
$$;
revoke all on function private.is_blocked(uuid) from public;
grant execute on function private.is_blocked(uuid) to authenticated;

create function private.block_cleanup() returns trigger
language plpgsql security definer set search_path to '' as $$
begin
  delete from public.friendships where (requester = new.blocker and addressee = new.blocked) or (requester = new.blocked and addressee = new.blocker);
  delete from public.duels where (challenger = new.blocker and opponent = new.blocked) or (challenger = new.blocked and opponent = new.blocker);
  delete from public.nudges where (from_user = new.blocker and to_user = new.blocked) or (from_user = new.blocked and to_user = new.blocker);
  return null;
end; $$;
revoke all on function private.block_cleanup() from public;
create trigger blocks_cleanup after insert on public.blocks for each row execute function private.block_cleanup();

alter policy "send friend request" on public.friendships
  with check (requester = (select auth.uid()) and status = 'pending' and not private.is_blocked(addressee));
alter policy "see comments on visible posts" on public.comments
  using (exists (select 1 from public.posts p where p.id = comments.post_id) and not private.is_blocked(user_id));

create or replace function public.search_profiles(q text) returns table(id uuid, username text, display_name text)
language sql stable security definer set search_path to '' as $$
  select p.id, p.username, p.display_name from public.profiles p
  where char_length(q) >= 2 and q ~ '^[a-z0-9_]+$' and starts_with(p.username, q) and p.id <> (select auth.uid())
    and not private.is_blocked(p.id)
  order by p.username limit 10;
$$;

-- 4. Report (write-only for users; the owner reads them in the Supabase dashboard)
create table public.reports (
  id bigint generated always as identity primary key,
  reporter uuid references public.profiles(id) on delete set null,
  target_user uuid references public.profiles(id) on delete set null,
  post_id uuid references public.posts(id) on delete set null,
  comment_id bigint references public.comments(id) on delete set null,
  reason text not null check (reason in ('spam','harassment','nudity','violence','hate','self-harm','other')),
  details text check (char_length(details) <= 500),
  created_at timestamptz not null default now()
);
create index reports_reporter on public.reports (reporter);
create index reports_target on public.reports (target_user);
create index reports_post on public.reports (post_id);
create index reports_comment on public.reports (comment_id);
alter table public.reports enable row level security;
revoke all on public.reports from anon, authenticated;
grant insert (reporter, target_user, post_id, comment_id, reason, details) on public.reports to authenticated;
create policy "send a report" on public.reports for insert to authenticated with check (reporter = (select auth.uid()));
