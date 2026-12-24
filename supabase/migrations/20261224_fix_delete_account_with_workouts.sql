create or replace function private.log_delete() returns trigger
language plpgsql security definer set search_path to '' as $$
begin
  -- when the whole account is being deleted the profile is already gone, so there is nothing to remember
  insert into public.deleted_items (user_id, kind, id)
    select old.user_id, tg_argv[0], old.id where exists (select 1 from public.profiles p where p.id = old.user_id)
    on conflict do nothing;
  return old;
end; $$;
