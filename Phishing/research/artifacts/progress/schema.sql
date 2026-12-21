-- Apply only to the dedicated project chosen for Atlas. Tasks are PUBLICLY writable.
begin;
create table public.atlas_tasks (
  id uuid primary key default gen_random_uuid(),
  title text not null check (length(trim(title)) between 1 and 180),
  description text not null default '' check (length(description) <= 4000),
  assignee text check (assignee is null or assignee in ('Thắng', 'Tân', 'Thái')),
  status text not null default 'todo' check (status in ('todo','doing','review','done')),
  priority text not null default 'medium' check (priority in ('low','medium','high')),
  phase text not null default 'Chung' check (length(phase) between 1 and 80),
  due_date date,
  revision bigint not null default 1,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
alter table public.atlas_tasks enable row level security;
revoke all on public.atlas_tasks from anon, authenticated;
grant select, insert, update, delete on public.atlas_tasks to anon, authenticated;
-- Everyone with the public project URL/key can read, add, edit and delete tasks.
create policy atlas_task_read on public.atlas_tasks for select to anon, authenticated using (true);
create policy atlas_task_insert on public.atlas_tasks for insert to anon, authenticated with check (true);
create policy atlas_task_update on public.atlas_tasks for update to anon, authenticated using (true) with check (true);
create policy atlas_task_delete on public.atlas_tasks for delete to anon, authenticated using (true);
create function public.atlas_task_revision() returns trigger language plpgsql set search_path = '' as $$
begin
  new.id := old.id;
  new.created_at := old.created_at;
  new.revision := old.revision + 1;
  new.updated_at := pg_catalog.now();
  return new;
end;
$$;
create trigger atlas_task_before_update before update on public.atlas_tasks for each row execute function public.atlas_task_revision();
commit;
