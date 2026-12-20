from flask_admin.contrib.sqla import ModelView
from flask_admin.menu import MenuLink

from app.announcements.announcements_model import Announcements
from app.auditor_certificate.model import AuditorCertificate
from app.bank_guarantee.bg_models import BankGuarantee
from app.brs.models import (
    BRS,
    BankReconAccountDetails,
    BankReconExcessCredit,
    BankReconShortCredit,
    BRSMonth,
    DeleteEntries,
    Outstanding,
)
from app.brs_centralised_cheque.models import (
    CentralisedChequeDetails,
    CentralisedChequeEnableDelete,
    CentralisedChequeInstrumentStaleDetails,
    CentralisedChequeInstrumentUnencashedDetails,
    CentralisedChequeSummary,
)
from app.brs_imprest.models import (
    BankReconImprestDetails,
    BankReconImprestSummary,
    BankReconImprestUnencashedDetails,
)
from app.brs_local_collection.models import (
    BankReconLocalCollectionDetails,
    BankReconLocalCollectionExcessCredit,
    BankReconLocalCollectionOutstanding,
    BankReconLocalCollectionShortCredit,
    BankReconLocalCollectionSummary,
)
from app.brs_tieups.models import (
    BankReconTieupDetails,
    BankReconTieupExcessCredit,
    BankReconTieupOutstanding,
    BankReconTieupShortCredit,
    BankReconTieupSummary,
)
from app.budget.budget_model import BudgetAllocation, BudgetUtilization
from app.cfac_flask_admin.model_views import (
    BRSCCDetailView,
    BRSCCSummaryView,
    BRSImprestSummaryView,
    BRSLCSummaryView,
    BRSTieupSummaryView,
    BRSView,
    BudgetAllocationView,
    BudgetUtilizationView,
    FundBankStatementView,
    LienView,
    OSView,
    PoolCreditView,
    ReconSummaryView,
    UserView,
)
from app.ci_changes.models import ChangeInstruction
from app.coinsurance.coinsurance_model import (
    Coinsurance,
    CoinsuranceBalanceGeneralLedgerCodeFlagSheet,
    CoinsuranceBalances,
    CoinsuranceBalanceZoneFlagSheet,
    CoinsuranceBankMandate,
    CoinsuranceCashCall,
    CoinsuranceLog,
    CoinsuranceReceipts,
    CoinsuranceReceiptsJournalVoucher,
    CoinsuranceTokenRequestId,
    Remarks,
    Settlement,
)
from app.contacts.contacts_model import Contacts
from app.contracts.contracts_model import Contracts
from app.correspondence.models import Circular, InwardDocument, OutwardDocument
from app.direct_debits.model import DirectDebit, RegionalManagerEmailAddress
from app.employee_leave_balance.model import PrivilegeLeaveBalance, SickLeaveBalance
from app.escalation_matrix.models import EscalationMatrix
from app.fund_flow_summary.models import (
    FundFlowBankCharges,
    FundInflowSummary,
    FundOutflowSummary,
)
from app.fund_intimation.models import FundIntimation
from app.funds.funds_model import (
    FundAmountGivenToInvestment,
    FundBankAccountNumbers,
    FundBankStatement,
    FundDailyOutflow,
    FundDailySheet,
    FundFlagSheet,
    FundJournalVoucherFlagSheet,
    FundMajorOutgo,
    FundOutflowLabel,
    FundSignatory,
)
from app.ho_accounts.ho_accounts_model import (
    HeadOfficeAccountsTracker,
    HeadOfficeBankReconTracker,
)
from app.ho_ro_recon.ho_ro_recon_model import ReconEntries, ReconSummary
from app.knowledge_base.knowledge_base_model import KnowledgeBase
from app.leave_management.leave_model import (
    AttendanceRegister,
    EmployeeData,
    LeaveApplication,
    LeaveBalance,
    LeaveSubmissionData,
    PublicHoliday,
)
from app.lien.lien_model import Lien, LienRegionalOfficeEmailAddress
from app.mis_tracker.mis_model import MisTracker
from app.outstanding_expenses.os_model import OutstandingExpenses
from app.pg_tieup.pg_tieup_model import PaymentGatewayTieup
from app.pool_credits.pool_credits_model import (
    PoolCredits,
    PoolCreditsJournalVoucher,
    PoolCreditsPortal,
)
from app.record_management.models import Record
from app.refund_dqr.models import DqrMachines, DqrRefund
from app.ro_audit_report.models import (
    AuditorRegionalOfficeMapping,
    RegionalOfficeAuditObservation,
    RegionalOfficeAuditReport,
)
from app.tickets.tickets_model import TicketRemarks, Tickets
from app.todo.models import Notification, Task
from app.users.user_model import LogUser, MailConfig, User
from app.work_allocation.models import WorkAllocation
from extensions import admin, db
from flask_admin_models import DefaultModelView

admin.add_link(MenuLink(name="Go to main app", category="", url="/"))

admin.add_sub_category(name="BRS", parent_name="BRS")
admin.add_sub_category(name="BRS_CC", parent_name="BRS_CC")
admin.add_sub_category(name="BRS_Imprest", parent_name="BRS_Imprest")
admin.add_sub_category(name="BRS_LC", parent_name="BRS_LC")
admin.add_sub_category(name="BRS_Tieup", parent_name="BRS_Tieup")
admin.add_sub_category(name="Budget", parent_name="Budget")
admin.add_sub_category(name="Coinsurance", parent_name="Coinsurance")
admin.add_sub_category(name="Correspondence", parent_name="Correspondence")
admin.add_sub_category(name="DD debits", parent_name="DD debits")
admin.add_sub_category(name="Funds", parent_name="Funds")
admin.add_sub_category(name="Fund flow summary", parent_name="Fund flow summary")
admin.add_sub_category(name="Fund intimation", parent_name="Fund intimation")
admin.add_sub_category(name="HO_checklist", parent_name="HO_checklist")
admin.add_sub_category(name="HORO_recon", parent_name="HORORecon")
admin.add_sub_category(name="Leave management", parent_name="Leave management")
admin.add_sub_category(name="Leave balance", parent_name="Leave balance")
admin.add_sub_category(name="Lien", parent_name="Lien")
admin.add_sub_category(name="PoolCredits", parent_name="PoolCredits")
admin.add_sub_category(name="Records", parent_name="Record")
admin.add_sub_category(name="Refund - DQR", parent_name="Refund DQR")
admin.add_sub_category(name="RO Audit reports", parent_name="RO Audit")
admin.add_sub_category(name="TODO", parent_name="TODO")
admin.add_sub_category(name="Tickets", parent_name="Tickets")
admin.add_sub_category(name="Users", parent_name="Users")
admin.add_sub_category(name="Work allocation", parent_name="Work allocation")


# audit certificate
admin.add_view(ModelView(AuditorCertificate, db, endpoint="ac_"))

# announcements
admin.add_view(ModelView(Announcements, db, endpoint="announcements_"))

# bank guarantee
admin.add_view(ModelView(BankGuarantee, db, endpoint="bg_"))

# BRS models
admin.add_view(BRSView(BRS, db, endpoint="brs_", category="BRS"))
admin.add_view(DefaultModelView(BRSMonth, db, endpoint="brs_month_", category="BRS"))
admin.add_view(ModelView(Outstanding, db, endpoint="outstanding_", category="BRS"))
admin.add_view(ModelView(DeleteEntries, db, endpoint="delete_entries_", category="BRS"))
admin.add_view(
    ModelView(
        BankReconExcessCredit,
        db,
        endpoint="excess_credit_entries_",
        category="BRS",
    )
)
admin.add_view(
    ModelView(
        BankReconShortCredit,
        db,
        endpoint="short_credit_entries_",
        category="BRS",
    )
)

admin.add_view(
    ModelView(BankReconAccountDetails, db, endpoint="bank_account_", category="BRS")
)

# brs_cc

admin.add_view(
    BRSCCSummaryView(
        CentralisedChequeSummary, db, endpoint="cc_summary", category="BRS_CC"
    )
)
admin.add_view(
    BRSCCDetailView(
        CentralisedChequeDetails, db, endpoint="cc_details", category="BRS_CC"
    )
)
admin.add_view(
    ModelView(
        CentralisedChequeInstrumentStaleDetails,
        db,
        endpoint="cc_stale",
        category="BRS_CC",
    )
)
admin.add_view(
    ModelView(
        CentralisedChequeInstrumentUnencashedDetails,
        db,
        endpoint="cc_unencashed",
        category="BRS_CC",
    )
)
admin.add_view(
    ModelView(
        CentralisedChequeEnableDelete,
        db,
        endpoint="cc_delete",
        category="BRS_CC",
    )
)

# brs_imprest
admin.add_view(
    BRSImprestSummaryView(
        BankReconImprestSummary,
        db,
        endpoint="imprest_summary",
        category="BRS_Imprest",
    )
)
admin.add_view(
    ModelView(
        BankReconImprestDetails,
        db,
        endpoint="imprest_details",
        category="BRS_Imprest",
    )
)
admin.add_view(
    ModelView(
        BankReconImprestUnencashedDetails,
        db,
        endpoint="imprest_unencashed_details",
        category="BRS_Imprest",
    )
)
# brs_lc
admin.add_view(
    BRSLCSummaryView(
        BankReconLocalCollectionSummary,
        db,
        endpoint="lc_summary",
        category="BRS_LC",
    )
)
admin.add_view(
    ModelView(
        BankReconLocalCollectionDetails,
        db,
        endpoint="lc_details",
        category="BRS_LC",
    )
)
admin.add_view(
    ModelView(
        BankReconLocalCollectionOutstanding,
        db,
        endpoint="lc_os",
        category="BRS_LC",
    )
)
admin.add_view(
    ModelView(
        BankReconLocalCollectionShortCredit,
        db,
        endpoint="lc_sc",
        category="BRS_LC",
    )
)
admin.add_view(
    ModelView(
        BankReconLocalCollectionExcessCredit,
        db,
        endpoint="lc_ec",
        category="BRS_LC",
    )
)

# brs_tieups
admin.add_view(
    BRSTieupSummaryView(
        BankReconTieupSummary,
        db,
        endpoint="tieup_summary",
        category="BRS_tieup",
    )
)
admin.add_view(
    ModelView(
        BankReconTieupDetails,
        db,
        endpoint="tieup_details",
        category="BRS_tieup",
    )
)
admin.add_view(
    ModelView(
        BankReconTieupOutstanding,
        db,
        endpoint="tieup_os",
        category="BRS_tieup",
    )
)
admin.add_view(
    ModelView(
        BankReconTieupShortCredit,
        db,
        endpoint="tieup_sc",
        category="BRS_tieup",
    )
)
admin.add_view(
    ModelView(
        BankReconTieupExcessCredit,
        db,
        endpoint="tieup_ec",
        category="BRS_tieup",
    )
)


# budget
admin.add_view(
    BudgetAllocationView(
        BudgetAllocation,
        db,
        endpoint="budget_allocation_",
        category="Budget",
    )
)

admin.add_view(
    BudgetUtilizationView(
        BudgetUtilization,
        db,
        endpoint="budget_utilization_",
        category="Budget",
    )
)

admin.add_view(
    ModelView(ChangeInstruction, db, endpoint="ci_", category="Change Instruction")
)
# coinsurance
admin.add_view(
    ModelView(Coinsurance, db, endpoint="coinsurance_", category="Coinsurance")
)
admin.add_view(
    ModelView(Settlement, db, endpoint="settlement_", category="Coinsurance")
)
admin.add_view(ModelView(Remarks, db, endpoint="remarks_", category="Coinsurance"))
admin.add_view(
    ModelView(CoinsuranceLog, db, endpoint="coinsurance_log_", category="Coinsurance")
)
admin.add_view(
    ModelView(
        CoinsuranceBalances,
        db,
        endpoint="coinsurance_balances_",
        category="Coinsurance",
    )
)
admin.add_view(
    ModelView(
        CoinsuranceBalanceGeneralLedgerCodeFlagSheet,
        db,
        endpoint="coinsurance_balances_gl_code",
        category="Coinsurance",
    )
)
admin.add_view(
    ModelView(
        CoinsuranceBalanceZoneFlagSheet,
        db,
        endpoint="coinsurance_balances_zone",
        category="Coinsurance",
    )
)
admin.add_view(
    ModelView(
        CoinsuranceCashCall,
        db,
        endpoint="coinsurance_cashcall",
        category="Coinsurance",
    )
)

admin.add_view(
    ModelView(
        CoinsuranceBankMandate,
        db,
        endpoint="coinsurance_bankmandate",
        category="Coinsurance",
    )
)

admin.add_view(
    ModelView(
        CoinsuranceReceipts,
        db,
        endpoint="coinsurance_receipts",
        category="Coinsurance",
    )
)
admin.add_view(
    ModelView(
        CoinsuranceReceiptsJournalVoucher,
        db,
        endpoint="coinsurance_receipts_jv",
        category="Coinsurance",
    )
)

admin.add_view(
    ModelView(
        CoinsuranceTokenRequestId,
        db,
        endpoint="coinsurance_token_request_id",
        category="Coinsurance",
    )
)

# contacts
admin.add_view(ModelView(Contacts, db, endpoint="contacts_"))

# contracts
admin.add_view(ModelView(Contracts, db, endpoint="contracts_"))

# Correspondence
admin.add_view(ModelView(Circular, db, endpoint="circular_", category="Correspondence"))
admin.add_view(
    ModelView(InwardDocument, db, endpoint="inward_", category="Correspondence")
)
admin.add_view(
    ModelView(OutwardDocument, db, endpoint="outward_", category="Correspondence")
)

# dd debits
admin.add_view(ModelView(DirectDebit, db, endpoint="dd_debits_", category="DD Debits"))
admin.add_view(
    ModelView(
        RegionalManagerEmailAddress,
        db,
        endpoint="dd_debits_rm_email",
        category="DD Debits",
    )
)
# escalation matrix
admin.add_view(ModelView(EscalationMatrix, db, endpoint="em_"))
# funds
admin.add_view(
    DefaultModelView(
        FundAmountGivenToInvestment,
        db,
        endpoint="funds_investment",
        category="Funds",
    )
)
admin.add_view(
    DefaultModelView(
        FundBankAccountNumbers,
        db,
        endpoint="funds_bankaccountnumbers",
        category="Funds",
    )
)
admin.add_view(
    FundBankStatementView(
        FundBankStatement, db, endpoint="funds_bank_statement", category="Funds"
    )
)
admin.add_view(
    DefaultModelView(
        FundDailyOutflow, db, endpoint="funds_daily_outflow", category="Funds"
    )
)
admin.add_view(
    DefaultModelView(FundFlagSheet, db, endpoint="funds_flag_sheet", category="Funds")
)
admin.add_view(
    DefaultModelView(FundMajorOutgo, db, endpoint="funds_major_outgo", category="Funds")
)
admin.add_view(
    DefaultModelView(FundDailySheet, db, endpoint="funds_daily_sheet", category="Funds")
)
admin.add_view(
    DefaultModelView(
        FundJournalVoucherFlagSheet,
        db,
        endpoint="funds_jv_flag_sheet",
        category="Funds",
    )
)

admin.add_view(
    ModelView(
        FundOutflowLabel,
        db,
        endpoint="funds_outflow_label",
        category="Funds",
    )
)

admin.add_view(
    ModelView(
        FundSignatory,
        db,
        endpoint="funds_signatory",
        category="Funds",
    )
)

# fund flow summary
admin.add_view(
    DefaultModelView(
        FundInflowSummary,
        db,
        endpoint="inflow_summary_",
        category="Fund flow summary",
    )
)
admin.add_view(
    DefaultModelView(
        FundOutflowSummary,
        db,
        endpoint="outflow_summary_",
        category="Fund flow summary",
    )
)

admin.add_view(
    DefaultModelView(
        FundFlowBankCharges,
        db,
        endpoint="ff_bank_charges_summary_",
        category="Fund flow summary",
    )
)

# fund intimation
admin.add_view(
    ModelView(
        FundIntimation,
        db,
        endpoint="fund_intimation_",
        category="Fund intimation",
    )
)

# ho checklist
admin.add_view(
    DefaultModelView(
        HeadOfficeBankReconTracker,
        db,
        endpoint="recon",
        category="HO_checklist",
    )
)
admin.add_view(
    DefaultModelView(
        HeadOfficeAccountsTracker,
        db,
        endpoint="general",
        category="HO_checklist",
    )
)

# horo recon
admin.add_view(
    DefaultModelView(ReconEntries, db, endpoint="entries", category="HORO_recon")
)
admin.add_view(
    ReconSummaryView(ReconSummary, db, endpoint="summary", category="HORO_recon")
)

# knowledge base
admin.add_view(ModelView(KnowledgeBase, db, endpoint="kb_"))


# leave management
admin.add_view(
    DefaultModelView(
        EmployeeData,
        db,
        endpoint="employee_data",
        category="Leave management",
    )
)

admin.add_view(
    DefaultModelView(
        AttendanceRegister,
        db,
        endpoint="attendance_register",
        category="Leave management",
    )
)


admin.add_view(
    DefaultModelView(
        LeaveBalance,
        db,
        endpoint="leave_balance",
        category="Leave management",
    )
)

admin.add_view(
    DefaultModelView(
        LeaveApplication,
        db,
        endpoint="leave_application",
        category="Leave management",
    )
)


admin.add_view(
    DefaultModelView(
        LeaveSubmissionData,
        db,
        endpoint="leave_submission",
        category="Leave management",
    )
)

admin.add_view(
    DefaultModelView(
        PublicHoliday,
        db,
        endpoint="public_holiday",
        category="Leave management",
    )
)

# leave balance
admin.add_view(
    DefaultModelView(
        PrivilegeLeaveBalance,
        db,
        endpoint="PL",
        category="Leave balance",
    )
)

admin.add_view(
    DefaultModelView(
        SickLeaveBalance,
        db,
        endpoint="SL",
        category="Leave balance",
    )
)

# lien
admin.add_view(
    LienView(
        Lien,
        db,
        endpoint="lien_",
        category="Lien",
    )
)
admin.add_view(
    ModelView(
        LienRegionalOfficeEmailAddress,
        db,
        endpoint="lien_email",
        category="Lien",
    )
)

# mis tracker
admin.add_view(ModelView(MisTracker, db, endpoint="mistracker_"))

# outstanding expenses
admin.add_view(OSView(OutstandingExpenses, db, endpoint="os_"))

# pg tieup
admin.add_view(
    DefaultModelView(
        PaymentGatewayTieup,
        db,
        endpoint="pg_tieup_",
    )
)

# pool credits
admin.add_view(
    PoolCreditView(PoolCredits, db, endpoint="pool_credits_", category="Pool credits")
)

admin.add_view(
    DefaultModelView(
        PoolCreditsPortal,
        db,
        endpoint="pool_credits_portal_",
        category="Pool credits",
    )
)

admin.add_view(
    DefaultModelView(
        PoolCreditsJournalVoucher,
        db,
        endpoint="pool_credits_jv_",
        category="Pool credits",
    )
)
# record management
admin.add_view(ModelView(Record, db, endpoint="record_mgmt_"))

# refund - dqr
admin.add_view(
    DefaultModelView(DqrRefund, db, endpoint="refund_dqr_", category="Refund DQR")
)
admin.add_view(
    DefaultModelView(
        DqrMachines, db, endpoint="refund_dqr_machines", category="Refund DQR"
    )
)

# ro_audit
admin.add_view(
    DefaultModelView(
        RegionalOfficeAuditReport,
        db,
        endpoint="ro_audit_report_",
        category="RO Audit",
    )
)
admin.add_view(
    DefaultModelView(
        RegionalOfficeAuditObservation,
        db,
        endpoint="ro_audit_observations_",
        category="RO Audit",
    )
)

admin.add_view(
    DefaultModelView(
        AuditorRegionalOfficeMapping,
        db,
        endpoint="ro_audit_ro_mapping_",
        category="RO Audit",
    )
)


# todo
admin.add_view(ModelView(Task, db, endpoint="task_", category="Todo"))
admin.add_view(ModelView(Notification, db, endpoint="notif_", category="Todo"))


# tickets
admin.add_view(DefaultModelView(Tickets, db, endpoint="tickets_", category="Tickets"))
admin.add_view(
    DefaultModelView(TicketRemarks, db, endpoint="tickets_remarks_", category="Tickets")
)

# users
admin.add_view(UserView(User, db, endpoint="user_", category="Users"))
admin.add_view(DefaultModelView(LogUser, db, endpoint="log_user_", category="Users"))
admin.add_view(
    DefaultModelView(MailConfig, db, endpoint="mail_config_", category="Users")
)


# work allocation
admin.add_view(
    DefaultModelView(
        WorkAllocation,
        db,
        endpoint="work_allocation_",
        category="Work allocation",
    )
)
