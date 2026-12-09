-- BizPilot Supabase Row Level Security & Storage Policies (Section 27A)
-- Executed automatically during PostgreSQL migrations.

CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE EXTENSION IF NOT EXISTS vector;

-- Helper: extract business_id from Supabase JWT app_metadata
CREATE OR REPLACE FUNCTION public.current_business_id()
RETURNS uuid
LANGUAGE sql
STABLE
AS $$
  SELECT NULLIF(
    COALESCE(
      current_setting('request.jwt.claims', true)::jsonb -> 'app_metadata' ->> 'business_id',
      current_setting('request.jwt.claims', true)::jsonb ->> 'business_id'
    ),
    ''
  )::uuid;
$$;

-- Helper: extract role from Supabase JWT app_metadata
CREATE OR REPLACE FUNCTION public.current_user_role()
RETURNS text
LANGUAGE sql
STABLE
AS $$
  SELECT COALESCE(
    current_setting('request.jwt.claims', true)::jsonb -> 'app_metadata' ->> 'role',
    current_setting('request.jwt.claims', true)::jsonb ->> 'role',
    'anon'
  );
$$;

-- Businesses: users can only read/update their own business
ALTER TABLE public.businesses ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS businesses_tenant_select ON public.businesses;
CREATE POLICY businesses_tenant_select ON public.businesses
  FOR SELECT USING (id = public.current_business_id());
DROP POLICY IF EXISTS businesses_owner_update ON public.businesses;
CREATE POLICY businesses_owner_update ON public.businesses
  FOR UPDATE USING (id = public.current_business_id() AND public.current_user_role() = 'owner');

-- Global read-only reference tables (catalog_templates, festivals)
ALTER TABLE public.catalog_templates ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS catalog_templates_auth_read ON public.catalog_templates;
CREATE POLICY catalog_templates_auth_read ON public.catalog_templates
  FOR SELECT USING (public.current_user_role() <> 'anon');

ALTER TABLE public.festivals ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS festivals_auth_read ON public.festivals;
CREATE POLICY festivals_auth_read ON public.festivals
  FOR SELECT USING (public.current_user_role() <> 'anon');

-- Audit log: insert-only by backend/authenticated tenant, read-only for owner, NO update/delete
ALTER TABLE public.audit_log ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS audit_log_owner_read ON public.audit_log;
CREATE POLICY audit_log_owner_read ON public.audit_log
  FOR SELECT USING (business_id = public.current_business_id() AND public.current_user_role() = 'owner');
DROP POLICY IF EXISTS audit_log_tenant_insert ON public.audit_log;
CREATE POLICY audit_log_tenant_insert ON public.audit_log
  FOR INSERT WITH CHECK (business_id = public.current_business_id());

-- Standard tenant isolation policy across all business-owned tables
DO $$
DECLARE
  tbl text;
  tenant_tables text[] := ARRAY[
    'users','customers','suppliers','products','product_units','product_aliases',
    'supplier_prices','invoices','invoice_items','quotations','payments','payment_checks',
    'credit_notes','held_bills','returns','stock_movements','purchase_orders','po_items',
    'supplier_threads','day_closes','messages','message_templates','tasks','reminders',
    'expenses','staff','attendance','staff_events','loyalty_points','loyalty_cards',
    'loyalty_stamps','deliveries','goals','files','exports','accountant_links',
    'integration_status','batches','appointments','restaurant_tables','product_variants',
    'agent_actions','agent_memory','conversations','knowledge_chunks','demand_misses',
    'autonomy_rules','leak_findings','promises','coach_tips','health_scores'
  ];
BEGIN
  FOREACH tbl IN ARRAY tenant_tables LOOP
    EXECUTE format('ALTER TABLE public.%I ENABLE ROW LEVEL SECURITY;', tbl);
    EXECUTE format('DROP POLICY IF EXISTS %I_tenant_all ON public.%I;', tbl, tbl);
    EXECUTE format(
      'CREATE POLICY %I_tenant_all ON public.%I FOR ALL USING (business_id = public.current_business_id()) WITH CHECK (business_id = public.current_business_id());',
      tbl, tbl
    );
  END LOOP;
END $$;

-- Private Supabase Storage bucket path-prefix policies (business_id/...)
DO $$
BEGIN
  IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_schema = 'storage' AND table_name = 'objects') THEN
    DROP POLICY IF EXISTS bizpilot_storage_tenant_select ON storage.objects;
    CREATE POLICY bizpilot_storage_tenant_select ON storage.objects
      FOR SELECT USING (
        bucket_id IN ('invoices', 'receipts', 'voice-notes', 'product-images')
        AND (storage.foldername(name))[1] = public.current_business_id()::text
      );
    DROP POLICY IF EXISTS bizpilot_storage_tenant_insert ON storage.objects;
    CREATE POLICY bizpilot_storage_tenant_insert ON storage.objects
      FOR INSERT WITH CHECK (
        bucket_id IN ('invoices', 'receipts', 'voice-notes', 'product-images')
        AND (storage.foldername(name))[1] = public.current_business_id()::text
      );
  END IF;
END $$;
