# Golden Touch Foundation — Admin Portal setup

The responsive portal is deployed at https://goldentouchfoundation.co.ke/admin/. It uses Supabase Auth, Postgres and Row Level Security (RLS). No passwords, service-role keys or database secrets are stored in this repository.

## Connect Supabase
1. Create or select the foundation's Supabase project.
2. In Project Settings → API, copy the Project URL and the publishable/anon key. Never use the service_role key in browser code.
3. Edit admin/index.html and replace the empty SUPABASE_URL and SUPABASE_ANON_KEY constants with those two public values. The publishable key is designed for browser use; RLS protects data.
4. Run supabase/schema.sql in the Supabase SQL Editor.

## Create the two initial leaders
1. In Supabase Authentication → Users, invite the National Executive Director and President using their verified organizational email addresses.
2. Each person accepts the invitation and creates their own password. Do not share a common password.
3. Copy each Auth user's UUID.
4. Run the final INSERT statement in supabase/schema.sql after replacing its UUID placeholders with those exact user IDs. Do not assign leadership privileges based only on an email address.
5. Test each leader login at /admin/. Other accounts must be denied unless explicitly provisioned.

## Roles and security
- National Executive Director and President: full leadership access.
- Content Editor and Communications Officer: administrator accounts for later least-privilege assignment.
- RLS protects all tables. Public users can only read published public-facing content and submit contact/volunteer forms.
- Donations, messages, volunteer applications, admin accounts and audit logs are not publicly readable.
- The foundation-media bucket supports public reads for approved site assets; uploads require an authenticated foundation admin; deletion is limited to leaders.
- Never place a service_role key, database password or private API secret in this repository.

## Important publishing boundary
This portal manages content in Supabase. The current public homepage is static HTML, so saving a database record does not automatically change the public homepage. The public website must subsequently be connected to published Supabase content before records appear there.
