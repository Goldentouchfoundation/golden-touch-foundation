-- Golden Touch Foundation Supabase schema. Run in Supabase SQL Editor.
create extension if not exists pgcrypto;
create table if not exists public.admin_users(id uuid primary key references auth.users(id) on delete cascade,full_name text not null,role text not null check(role in('national_executive_director','president','content_editor','communications_officer')),active boolean not null default true,created_at timestamptz not null default now());
create or replace function public.is_foundation_admin() returns boolean language sql stable security definer set search_path=public as $$ select exists(select 1 from public.admin_users where id=auth.uid() and active); $$;
create or replace function public.is_foundation_leader() returns boolean language sql stable security definer set search_path=public as $$ select exists(select 1 from public.admin_users where id=auth.uid() and active and role in('national_executive_director','president')); $$;
create table if not exists public.site_pages(id uuid primary key default gen_random_uuid(),title text not null,slug text not null unique,summary text,content text,status text not null default 'draft' check(status in('draft','published','archived')),seo_title text,seo_description text,created_at timestamptz not null default now(),updated_at timestamptz not null default now());
create table if not exists public.projects(id uuid primary key default gen_random_uuid(),title text not null,slug text unique,summary text,description text,location text,status text not null default 'draft' check(status in('draft','published','archived')),cover_image text,created_at timestamptz not null default now(),updated_at timestamptz not null default now());
create table if not exists public.stories(id uuid primary key default gen_random_uuid(),title text not null,slug text unique,excerpt text,body text,author text,status text not null default 'draft' check(status in('draft','published','archived')),cover_image text,created_at timestamptz not null default now(),updated_at timestamptz not null default now());
create table if not exists public.events(id uuid primary key default gen_random_uuid(),title text not null,description text,venue text,starts_at timestamptz,ends_at timestamptz,status text not null default 'draft' check(status in('draft','published','archived')),registration_url text,created_at timestamptz not null default now(),updated_at timestamptz not null default now());
create table if not exists public.team_members(id uuid primary key default gen_random_uuid(),full_name text not null,position text not null,biography text,photo_url text,sort_order int not null default 0,is_published boolean not null default false,created_at timestamptz not null default now(),updated_at timestamptz not null default now());
create table if not exists public.impact_metrics(id uuid primary key default gen_random_uuid(),label text not null,value text not null,description text,period text,is_published boolean not null default false,created_at timestamptz not null default now());
create table if not exists public.donations(id uuid primary key default gen_random_uuid(),donor_name text,amount numeric(14,2) not null default 0,currency text not null default 'KES',campaign text,donation_date date,status text not null default 'pending' check(status in('received','pending','refunded')),reference text,created_at timestamptz not null default now());
create table if not exists public.volunteer_applications(id uuid primary key default gen_random_uuid(),full_name text not null,email text not null,phone text,skills text,message text,status text not null default 'new' check(status in('new','reviewing','approved','declined')),created_at timestamptz not null default now());
create table if not exists public.contact_messages(id uuid primary key default gen_random_uuid(),name text not null,email text not null,phone text,subject text,message text not null,status text not null default 'new' check(status in('new','read','replied','closed')),created_at timestamptz not null default now());
create table if not exists public.documents(id uuid primary key default gen_random_uuid(),title text not null,description text,file_url text not null,category text,status text not null default 'draft' check(status in('draft','published','archived')),created_at timestamptz not null default now());
create table if not exists public.gallery_items(id uuid primary key default gen_random_uuid(),title text not null,description text,file_url text not null,media_type text not null default 'image' check(media_type in('image','video')),is_published boolean not null default false,created_at timestamptz not null default now());
create table if not exists public.site_settings(id uuid primary key default gen_random_uuid(),setting_key text not null unique,setting_value text not null,description text,updated_at timestamptz not null default now());
create table if not exists public.audit_logs(id uuid primary key default gen_random_uuid(),actor_id uuid,actor_email text,action text not null,table_name text not null,record_id text,created_at timestamptz not null default now());
create or replace function public.audit_foundation_change() returns trigger language plpgsql security definer set search_path=public as $$ declare rid text; begin if TG_OP='DELETE' then rid:=OLD.id::text; else rid:=NEW.id::text; end if; insert into public.audit_logs(actor_id,actor_email,action,table_name,record_id) values(auth.uid(),auth.jwt()->>'email',TG_OP,TG_TABLE_NAME,rid); if TG_OP='DELETE' then return OLD; else return NEW; end if; end; $$;
do $$ declare t text; begin foreach t in array array['site_pages','projects','stories','events','team_members','impact_metrics','donations','volunteer_applications','contact_messages','documents','gallery_items','site_settings','admin_users'] loop execute format('drop trigger if exists audit_change on public.%I',t); execute format('create trigger audit_change after insert or update or delete on public.%I for each row execute function public.audit_foundation_change()',t); end loop; end $$;
create or replace function public.is_foundation_content_manager() returns boolean language sql stable security definer set search_path=public as $$ select exists(select 1 from public.admin_users where id=auth.uid() and active and role in('national_executive_director','president','content_editor')); $$;
create or replace function public.is_foundation_communications_manager() returns boolean language sql stable security definer set search_path=public as $$ select exists(select 1 from public.admin_users where id=auth.uid() and active and role in('national_executive_director','president','communications_officer')); $$;
do $$ declare t text; begin foreach t in array array['admin_users','site_pages','projects','stories','events','team_members','impact_metrics','donations','volunteer_applications','contact_messages','documents','gallery_items','site_settings','audit_logs'] loop
 execute format('alter table public.%I enable row level security',t);
 execute format('drop policy if exists admin_select on public.%I',t);
 execute format('drop policy if exists admin_insert on public.%I',t);
 execute format('drop policy if exists admin_update on public.%I',t);
 execute format('drop policy if exists admin_delete on public.%I',t);
 execute format('drop policy if exists leaders_full_access on public.%I',t);
 execute format('drop policy if exists editor_content_access on public.%I',t);
 execute format('drop policy if exists communications_access on public.%I',t);
end loop; end $$;
do $$ declare t text; begin foreach t in array array['admin_users','site_pages','projects','stories','events','team_members','impact_metrics','donations','volunteer_applications','contact_messages','documents','gallery_items','site_settings','audit_logs'] loop
 execute format('create policy leaders_full_access on public.%I for all to authenticated using(public.is_foundation_leader()) with check(public.is_foundation_leader())',t);
end loop; end $$;
do $$ declare t text; begin foreach t in array array['site_pages','projects','stories','events','team_members','impact_metrics','documents','gallery_items'] loop
 execute format('create policy editor_content_access on public.%I for all to authenticated using(public.is_foundation_content_manager()) with check(public.is_foundation_content_manager())',t);
end loop; end $$;
do $$ declare t text; begin foreach t in array array['contact_messages','volunteer_applications','stories','events','gallery_items'] loop
 execute format('create policy communications_access on public.%I for all to authenticated using(public.is_foundation_communications_manager()) with check(public.is_foundation_communications_manager())',t);
end loop; end $$;
drop policy if exists admin_self_select on public.admin_users;
create policy admin_self_select on public.admin_users for select to authenticated using(id=auth.uid() or public.is_foundation_leader());
create policy public_read_pages on public.site_pages for select to anon,authenticated using(status='published');
create policy public_read_projects on public.projects for select to anon,authenticated using(status='published');
create policy public_read_stories on public.stories for select to anon,authenticated using(status='published');
create policy public_read_events on public.events for select to anon,authenticated using(status='published');
create policy public_read_team on public.team_members for select to anon,authenticated using(is_published);
create policy public_read_impact on public.impact_metrics for select to anon,authenticated using(is_published);
create policy public_read_documents on public.documents for select to anon,authenticated using(status='published');
create policy public_read_gallery on public.gallery_items for select to anon,authenticated using(is_published);
create policy public_submit_contact on public.contact_messages for insert to anon,authenticated with check(length(name) between 1 and 120 and length(email) between 3 and 254 and length(message) between 1 and 5000);
create policy public_submit_volunteer on public.volunteer_applications for insert to anon,authenticated with check(length(full_name) between 1 and 120 and length(email) between 3 and 254);
insert into storage.buckets(id,name,public,file_size_limit,allowed_mime_types) values('foundation-media','foundation-media',true,26214400,array['image/jpeg','image/png','image/webp','image/gif','video/mp4','video/webm']) on conflict(id) do update set public=true,file_size_limit=26214400,allowed_mime_types=excluded.allowed_mime_types;
drop policy if exists foundation_media_public_read on storage.objects;
create policy foundation_media_public_read on storage.objects for select to anon,authenticated using(bucket_id='foundation-media');
drop policy if exists foundation_media_admin_insert on storage.objects;
create policy foundation_media_admin_insert on storage.objects for insert to authenticated with check(bucket_id='foundation-media' and public.is_foundation_admin());
drop policy if exists foundation_media_admin_update on storage.objects;
create policy foundation_media_admin_update on storage.objects for update to authenticated using(bucket_id='foundation-media' and public.is_foundation_admin()) with check(bucket_id='foundation-media' and public.is_foundation_admin());
drop policy if exists foundation_media_leader_delete on storage.objects;
create policy foundation_media_leader_delete on storage.objects for delete to authenticated using(bucket_id='foundation-media' and public.is_foundation_leader());
-- Bootstrap only after each leader has accepted a Supabase Auth invitation. Replace these placeholders with the exact Auth user UUIDs and run:
-- INSERT INTO public.admin_users(id,full_name,role) VALUES ('DIRECTOR_AUTH_USER_UUID','National Executive Director','national_executive_director'),('PRESIDENT_AUTH_USER_UUID','President','president');
