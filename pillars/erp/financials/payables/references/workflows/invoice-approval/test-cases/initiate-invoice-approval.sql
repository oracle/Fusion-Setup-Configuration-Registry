-- Approval initiation test helper for an existing invoice.
-- Internal Fusion test databases only; use a fresh SQLcl/SQL*Plus connection
-- with the required application-schema grants and functioning EDN/SOA services.
-- Set the configuration values below. Run with c_execute = FALSE for preflight,
-- then TRUE to submit. Use a valid Fusion user and a unique test request ID.
-- The request ID supplies session context; it does not submit a scheduled job.
-- PROCESS_INVOICES commits internally. A rollback cannot undo committed changes.
-- Run without another approval initiator processing the same invoice.
-- Verify downstream rule evaluation and approval outcomes separately.

set serveroutput on size unlimited
set autocommit off
set define off
whenever oserror exit failure rollback
whenever sqlerror exit failure rollback

declare
  -- EDIT THESE VALUES. Keep FALSE for preflight; use real test-environment data.
  c_invoice_id      constant number        := null;
  c_org_id          constant number        := null; -- Business unit ID
  c_user_guid       constant varchar2(32)  := null;
  c_user_name       constant varchar2(255) := null;
  c_test_request_id constant number        := null;
  c_execute        constant boolean       := false;

  l_invoice       ap_invoices_all%rowtype;
  l_timing        ap_system_parameters_all.approval_timing%type;
  l_validate      ap_system_parameters_all.validate_before_approval_flag%type;
  l_errbuf        varchar2(2000);
  l_retcode       number;
  l_hist_before   number;
  l_new_history   number;
  l_hold_count    number;
  l_session_owned boolean := false;

  procedure require(p_ok boolean, p_message varchar2) is
  begin
    if p_ok is null or not p_ok then
      raise_application_error(-20001, p_message);
    end if;
  end;

  procedure run_test is
  begin
    require(c_invoice_id is not null and c_invoice_id = trunc(c_invoice_id),
            'Set c_invoice_id to one existing invoice ID.');
    require(c_org_id is not null and c_org_id = trunc(c_org_id),
            'Set c_org_id to the expected business unit ID.');

    select * into l_invoice from ap_invoices_all
     where invoice_id = c_invoice_id and org_id = c_org_id;
    select nvl(approval_timing, 'N'), nvl(validate_before_approval_flag, 'N')
      into l_timing, l_validate from ap_system_parameters_all
     where org_id = c_org_id;

    dbms_output.put_line('Invoice: ' || l_invoice.invoice_num ||
                         '; ID=' || c_invoice_id || '; BU ID=' || c_org_id);
    dbms_output.put_line('Workflow status=' || l_invoice.wfapproval_status ||
                         '; ready=' || l_invoice.approval_ready_flag ||
                         '; validation status=' || l_invoice.approval_status);
    dbms_output.put_line('Validate before approval=' || l_validate ||
                         '; approval after accounting=' || l_timing);

    require(l_invoice.cancelled_date is null, 'Invoice is cancelled.');
    require(l_invoice.approval_ready_flag = 'Y', 'Invoice is not approval-ready.');
    require(l_invoice.wfapproval_status in
              ('REQUIRED', 'NEEDS WFREAPPROVAL', 'STOPPED'),
            'Status is outside the default PROCESS_INVOICES selection.');
    require(l_invoice.source is not null, 'Invoice source is missing.');
    if l_validate = 'Y' or l_timing = 'Y' then
      require(l_invoice.approval_status in ('APPROVED', 'UNPAID', 'AVAILABLE', 'FULL'),
              'The BU requires validation before approval.');
    else
      require(l_invoice.approval_status <> 'ORA_DRAFT',
              'Invoice is draft or its validation status is missing.');
    end if;
    if l_timing = 'Y' then
      require(nvl(ap_invoices_pkg.get_posting_status(c_invoice_id), 'N') = 'Y',
              'The BU requires accounting before approval.');
    end if;
    if l_invoice.source = 'IMAGE' then
      select count(*) into l_hold_count from ap_holds_all
       where invoice_id = c_invoice_id and hold_lookup_code = 'INCOMPLETE INVOICE'
         and release_lookup_code is null;
      require(l_hold_count = 0, 'Image invoice has an unreleased INCOMPLETE INVOICE hold.');
    end if;

    dbms_output.put_line('Basic eligibility checks passed. The package also checks');
    dbms_output.put_line('line totals, locks and release-specific conditions. Source');
    dbms_output.put_line('skip/autoapproval profiles can bypass workflow creation.');
    if not c_execute then
      dbms_output.put_line('PREFLIGHT ONLY: no session initialized or approval submitted.');
      return;
    end if;

    require(c_user_guid is not null and c_user_name is not null,
            'Set the valid Fusion test user GUID and username.');
    require(c_test_request_id > 0 and c_test_request_id = trunc(c_test_request_id),
            'Set a unique positive test-harness request ID.');
    require(nvl(l_invoice.request_id, -1) <> c_test_request_id,
            'This invoice already has that request ID; inspect the earlier run.');
    require(dbms_transaction.local_transaction_id(false) is null,
            'Use a fresh connection without uncommitted work; the API commits internally.');

    fnd_global.initialize_session(c_user_guid, c_user_name);
    l_session_owned := true;
    fnd_global.set_session_attribute('JOB_REQUEST_ID', c_test_request_id);
    fnd_global.set_session_attribute('ESS_C_CMD', 1);
    require(fnd_global.user_name = c_user_name, 'Fusion session username mismatch.');
    require(fnd_job.request_id = c_test_request_id, 'Fusion request context mismatch.');

    select nvl(max(approval_history_id), 0) into l_hist_before
      from ap_inv_aprvl_hist_all where invoice_id = c_invoice_id;

    ap_workflow_pkg.process_invoices(
      errbuf              => l_errbuf,
      retcode             => l_retcode,
      p_invoice_id        => c_invoice_id,
      p_vendor_id         => null,
      p_from_invoice_date => null,
      p_invoice_date_to   => null,
      p_org_id            => c_org_id,
      p_source            => null,
      p_approval_status   => null);

    dbms_output.put_line('Return code=' || nvl(to_char(l_retcode), 'NULL') ||
                         '; error=' || nvl(l_errbuf, '(none)'));
    select * into l_invoice from ap_invoices_all where invoice_id = c_invoice_id;
    dbms_output.put_line('Observed workflow status=' || l_invoice.wfapproval_status ||
                         '; request ID=' || l_invoice.request_id);
    require(l_retcode = 0 and l_errbuf is null,
            'The package reported an error. Inspect logs/history before retrying.');

    select count(*) into l_new_history from ap_inv_aprvl_hist_all
     where invoice_id = c_invoice_id and org_id = c_org_id
       and approval_history_id > l_hist_before
       and approval_request_id = c_test_request_id
       and history_type = 'DOCUMENTAPPROVAL' and response = 'INITIATED';
    require(l_new_history > 0,
            'No new initiation history for this request. The invoice may have been skipped, bypassed, locked or failed. Inspect logs before retrying.');
    dbms_output.put_line('INITIATION RECORDED. Check SOA/Transaction Console and');
    dbms_output.put_line('actual approvers/outcomes against the SRC test case. This');
    dbms_output.put_line('does not prove successful rule evaluation or final approval.');
    fnd_global.terminate_session;
    l_session_owned := false;
  end;
begin
  run_test;
exception
  when others then
    dbms_output.put_line('FAILED: ' || sqlerrm);
    if l_session_owned then
      dbms_output.put_line('The package may already have committed changes; do not retry blindly.');
      rollback;
      begin
        fnd_global.terminate_session;
      exception when others then null;
      end;
    end if;
    raise;
end;
/
