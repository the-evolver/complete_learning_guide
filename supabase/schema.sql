-- Run as project administrator. Add your Auth user UUID to members before signing in.
create table public.members (user_id uuid primary key references auth.users(id) on delete cascade);
create table public.documents (id text primary key,title text not null,body text not null);
create table public.tasks (id text primary key,category text not null,title text not null,details jsonb not null);
create table public.records (user_id uuid not null default auth.uid() references auth.users(id) on delete cascade, kind text not null check(kind in ('progress','notes','journal','jobs','mocks','projects')), id text not null, data jsonb not null, updated_at timestamptz not null default now(), primary key(user_id,kind,id));
alter table public.members enable row level security;
alter table public.documents enable row level security;
alter table public.tasks enable row level security;
alter table public.records enable row level security;
revoke all on public.members,public.documents,public.tasks,public.records from anon,authenticated;
grant select on public.members,public.documents,public.tasks to authenticated;
grant select,insert,update,delete on public.records to authenticated;
create policy own_membership on public.members for select to authenticated using(user_id=auth.uid());
create policy member_documents on public.documents for select to authenticated using(exists(select 1 from public.members where user_id=auth.uid()));
create policy member_tasks on public.tasks for select to authenticated using(exists(select 1 from public.members where user_id=auth.uid()));
create policy own_records on public.records for all to authenticated using(user_id=auth.uid() and exists(select 1 from public.members where user_id=auth.uid())) with check(user_id=auth.uid() and exists(select 1 from public.members where user_id=auth.uid()));
