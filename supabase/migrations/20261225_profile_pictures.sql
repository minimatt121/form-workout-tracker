-- A drawn face, stored as a short code such as a3000000. Never free text or a link.
alter table public.profiles add column avatar text;
alter table public.profiles add constraint profiles_avatar_check check (avatar ~ '^a[0-9]{7}$');
drop function public.search_profiles(text);
create function public.search_profiles(q text) returns table(id uuid, username text, display_name text, avatar text)
language sql stable security definer set search_path to '' as $$
  select p.id, p.username, p.display_name, p.avatar from public.profiles p
  where char_length(q) >= 2 and q ~ '^[a-z0-9_]+$' and starts_with(p.username, q) and p.id <> (select auth.uid())
    and not private.is_blocked(p.id)
  order by p.username limit 10;
$$;
revoke all on function public.search_profiles(text) from public, anon;
grant execute on function public.search_profiles(text) to authenticated, service_role;
