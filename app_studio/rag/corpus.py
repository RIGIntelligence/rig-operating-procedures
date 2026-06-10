"""corpus.py — Static curated domain pattern corpus for RAG.

Each entry defines a domain pattern with:
  - id: unique identifier
  - domain: short domain label (used in template context)
  - keywords: terms that trigger this domain (matched against spec text + page names)
  - archetype: which page archetype this best applies to
  - hints: domain-specific template context (stat labels, column names, sample rows, etc.)

This is intentionally STATIC — no scraping, no embeddings, no external deps.
Replace this module with a scraped corpus (from scraping-data-plan.md) when ready;
the retriever interface stays the same.

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

# ---------------------------------------------------------------------------
# Pattern record type (plain dict for zero-dep simplicity)
# ---------------------------------------------------------------------------

# Each pattern is a dict[str, Any] with the keys below.
# Hints are injected as Jinja2 context into archetype templates.

PATTERNS: list[dict] = [
    # ── Task / Project management ────────────────────────────────────────────
    {
        "id": "task-management",
        "domain": "task_management",
        "keywords": ["task", "todo", "project", "backlog", "sprint", "workflow",
                     "issue", "ticket", "milestone", "gantt", "roadmap"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Total Tasks", "Completed", "In Progress", "Overdue"],
            "stat_icons":  ["📋", "✅", "🔄", "⚠️"],
            "recent_title": "Recent Task Activity",
            "recent_columns": ["Task", "Assignee", "Status", "Due Date"],
            "table_entity": "tasks",
            "table_columns": ["id", "title", "status", "priority", "assignee", "due_date"],
            "form_fields": [
                {"name": "title", "label": "Task Title", "type": "text", "required": True},
                {"name": "description", "label": "Description", "type": "textarea"},
                {"name": "priority", "label": "Priority", "type": "select",
                 "options": ["low", "medium", "high", "critical"]},
                {"name": "assignee", "label": "Assignee", "type": "text"},
                {"name": "due_date", "label": "Due Date", "type": "text"},
            ],
        },
    },
    {
        "id": "task-management-kanban",
        "domain": "task_management",
        "keywords": ["task", "kanban", "board", "sprint", "scrum", "agile"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["Backlog", "In Progress", "Review", "Done"],
            "card_fields": ["title", "priority", "assignee", "story_points"],
            "table_entity": "tasks",
        },
    },
    {
        "id": "task-management-list",
        "domain": "task_management",
        "keywords": ["task", "todo", "issue", "ticket", "list"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "tasks",
            "table_columns": ["id", "title", "status", "priority", "assignee", "due_date"],
            "row_actions": ["View", "Edit", "Delete"],
            "search_placeholder": "Search tasks…",
            "empty_message": "No tasks yet. Create your first task to get started.",
        },
    },

    # ── E-commerce / Sales ──────────────────────────────────────────────────
    {
        "id": "ecommerce-dashboard",
        "domain": "ecommerce",
        "keywords": ["shop", "store", "ecommerce", "commerce", "product", "order",
                     "checkout", "cart", "inventory", "sales", "revenue", "customer",
                     "marketplace", "catalog"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Total Revenue", "Orders Today", "Active Customers", "Pending Shipments"],
            "stat_icons":  ["💰", "📦", "👥", "🚚"],
            "recent_title": "Recent Orders",
            "recent_columns": ["Order #", "Customer", "Amount", "Status"],
            "table_entity": "orders",
            "table_columns": ["order_id", "customer", "items", "total", "status", "date"],
            "form_fields": [
                {"name": "product_name", "label": "Product Name", "type": "text", "required": True},
                {"name": "price", "label": "Price ($)", "type": "number", "required": True},
                {"name": "stock", "label": "Stock Quantity", "type": "number"},
                {"name": "category", "label": "Category", "type": "select",
                 "options": ["Electronics", "Clothing", "Home", "Food", "Other"]},
                {"name": "description", "label": "Description", "type": "textarea"},
            ],
        },
    },
    {
        "id": "ecommerce-orders",
        "domain": "ecommerce",
        "keywords": ["order", "orders", "purchase", "transaction", "invoice"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "orders",
            "table_columns": ["order_id", "customer", "items", "total", "status", "date"],
            "row_actions": ["View", "Ship", "Refund"],
            "search_placeholder": "Search orders by ID or customer…",
            "empty_message": "No orders found. Orders will appear here once customers start purchasing.",
        },
    },

    # ── CRM / Sales pipeline ─────────────────────────────────────────────────
    {
        "id": "crm-dashboard",
        "domain": "crm",
        "keywords": ["crm", "lead", "prospect", "deal", "pipeline", "contact",
                     "opportunity", "sales", "account", "funnel", "relationship"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Total Leads", "Deals Won", "Pipeline Value", "Conversion Rate"],
            "stat_icons":  ["🎯", "🏆", "💼", "📈"],
            "recent_title": "Recent Activity",
            "recent_columns": ["Contact", "Company", "Stage", "Value"],
            "table_entity": "leads",
            "table_columns": ["id", "name", "company", "email", "stage", "value", "owner"],
            "form_fields": [
                {"name": "name", "label": "Contact Name", "type": "text", "required": True},
                {"name": "company", "label": "Company", "type": "text"},
                {"name": "email", "label": "Email", "type": "email", "required": True},
                {"name": "phone", "label": "Phone", "type": "tel"},
                {"name": "stage", "label": "Pipeline Stage", "type": "select",
                 "options": ["New", "Contacted", "Qualified", "Proposal", "Closed Won", "Closed Lost"]},
                {"name": "value", "label": "Deal Value ($)", "type": "number"},
            ],
        },
    },

    # ── Analytics / BI ───────────────────────────────────────────────────────
    {
        "id": "analytics-dashboard",
        "domain": "analytics",
        "keywords": ["analytics", "metrics", "kpi", "reporting", "insight",
                     "data", "dashboard", "monitor", "track", "performance",
                     "engagement", "retention", "growth", "funnel"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Total Users", "Active Today", "Avg Session", "Conversion"],
            "stat_icons":  ["👥", "🟢", "⏱️", "📊"],
            "recent_title": "Top Pages",
            "recent_columns": ["Page", "Views", "Unique Visitors", "Bounce Rate"],
            "table_entity": "events",
            "table_columns": ["event", "users", "sessions", "avg_duration", "bounce_rate", "date"],
            "form_fields": [
                {"name": "metric_name", "label": "Metric Name", "type": "text", "required": True},
                {"name": "target", "label": "Target Value", "type": "number"},
                {"name": "period", "label": "Period", "type": "select",
                 "options": ["Daily", "Weekly", "Monthly", "Quarterly"]},
            ],
        },
    },

    # ── HR / People management ───────────────────────────────────────────────
    {
        "id": "hr-dashboard",
        "domain": "hr",
        "keywords": ["hr", "employee", "staff", "people", "workforce", "recruit",
                     "hiring", "onboard", "payroll", "leave", "attendance", "team"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Total Employees", "New This Month", "On Leave", "Open Positions"],
            "stat_icons":  ["👥", "🆕", "🏖️", "📝"],
            "recent_title": "Recent Hires",
            "recent_columns": ["Name", "Department", "Role", "Start Date"],
            "table_entity": "employees",
            "table_columns": ["id", "name", "department", "role", "status", "start_date"],
            "form_fields": [
                {"name": "name", "label": "Full Name", "type": "text", "required": True},
                {"name": "email", "label": "Work Email", "type": "email", "required": True},
                {"name": "department", "label": "Department", "type": "select",
                 "options": ["Engineering", "Sales", "Marketing", "HR", "Finance", "Operations"]},
                {"name": "role", "label": "Job Title", "type": "text", "required": True},
                {"name": "start_date", "label": "Start Date", "type": "text"},
            ],
        },
    },
    {
        "id": "hr-employees",
        "domain": "hr",
        "keywords": ["employee", "staff", "user", "member", "person"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "employees",
            "table_columns": ["id", "name", "department", "role", "status", "start_date"],
            "row_actions": ["View Profile", "Edit", "Deactivate"],
            "search_placeholder": "Search employees by name or department…",
            "empty_message": "No employees found. Add team members to get started.",
        },
    },

    # ── Finance / Accounting ─────────────────────────────────────────────────
    {
        "id": "finance-dashboard",
        "domain": "finance",
        "keywords": ["finance", "accounting", "invoice", "expense", "budget",
                     "payment", "transaction", "ledger", "billing", "subscription"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Total Revenue", "Expenses", "Net Income", "Outstanding"],
            "stat_icons":  ["📈", "📉", "💵", "🔔"],
            "recent_title": "Recent Transactions",
            "recent_columns": ["Description", "Category", "Amount", "Date"],
            "table_entity": "transactions",
            "table_columns": ["id", "description", "category", "amount", "status", "date"],
            "form_fields": [
                {"name": "description", "label": "Description", "type": "text", "required": True},
                {"name": "amount", "label": "Amount ($)", "type": "number", "required": True},
                {"name": "category", "label": "Category", "type": "select",
                 "options": ["Revenue", "Expense", "Transfer", "Refund"]},
                {"name": "date", "label": "Date", "type": "text", "required": True},
                {"name": "notes", "label": "Notes", "type": "textarea"},
            ],
        },
    },

    # ── Content / Blog / Media ───────────────────────────────────────────────
    {
        "id": "content-dashboard",
        "domain": "content",
        "keywords": ["blog", "post", "article", "content", "media", "publish",
                     "cms", "editorial", "newsletter", "feed", "news"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Total Posts", "Published", "Drafts", "Page Views"],
            "stat_icons":  ["📝", "✅", "📄", "👁️"],
            "recent_title": "Recent Posts",
            "recent_columns": ["Title", "Author", "Status", "Published"],
            "table_entity": "posts",
            "table_columns": ["id", "title", "author", "status", "views", "published_at"],
            "form_fields": [
                {"name": "title", "label": "Post Title", "type": "text", "required": True},
                {"name": "slug", "label": "URL Slug", "type": "text"},
                {"name": "author", "label": "Author", "type": "text"},
                {"name": "status", "label": "Status", "type": "select",
                 "options": ["Draft", "Review", "Published", "Archived"]},
                {"name": "content", "label": "Content", "type": "textarea"},
            ],
        },
    },

    # ── SaaS / Subscription platform ────────────────────────────────────────
    {
        "id": "saas-dashboard",
        "domain": "saas",
        "keywords": ["saas", "subscription", "plan", "tier", "tenant", "workspace",
                     "feature flag", "usage", "quota", "trial", "billing cycle"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Active Subscriptions", "MRR", "Churn Rate", "Trials"],
            "stat_icons":  ["📊", "💰", "📉", "🆓"],
            "recent_title": "Recent Sign-Ups",
            "recent_columns": ["Company", "Plan", "MRR", "Status"],
            "table_entity": "accounts",
            "table_columns": ["id", "company", "plan", "mrr", "status", "created_at"],
            "form_fields": [
                {"name": "company", "label": "Company Name", "type": "text", "required": True},
                {"name": "email", "label": "Admin Email", "type": "email", "required": True},
                {"name": "plan", "label": "Plan", "type": "select",
                 "options": ["Free", "Starter", "Pro", "Enterprise"]},
                {"name": "seats", "label": "Seats", "type": "number"},
            ],
        },
    },

    # ── Support / Help desk ──────────────────────────────────────────────────
    {
        "id": "support-dashboard",
        "domain": "support",
        "keywords": ["support", "ticket", "help", "desk", "incident", "customer service",
                     "chat", "feedback", "bug report", "complaint", "escalation"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Open Tickets", "Resolved Today", "Avg Response", "CSAT"],
            "stat_icons":  ["🎫", "✅", "⚡", "⭐"],
            "recent_title": "Open Tickets",
            "recent_columns": ["Ticket", "Customer", "Priority", "Assigned"],
            "table_entity": "tickets",
            "table_columns": ["id", "subject", "customer", "priority", "status", "created_at"],
            "form_fields": [
                {"name": "subject", "label": "Subject", "type": "text", "required": True},
                {"name": "customer_email", "label": "Customer Email", "type": "email", "required": True},
                {"name": "priority", "label": "Priority", "type": "select",
                 "options": ["Low", "Medium", "High", "Critical"]},
                {"name": "description", "label": "Description", "type": "textarea", "required": True},
            ],
        },
    },

    # ── Generic / fallback ───────────────────────────────────────────────────
    {
        "id": "generic-dashboard",
        "domain": "generic",
        "keywords": [],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Total Items", "Active", "Pending", "Completed"],
            "stat_icons":  ["📦", "🟢", "⏳", "✅"],
            "recent_title": "Recent Activity",
            "recent_columns": ["Name", "Status", "Date", "Owner"],
            "table_entity": "items",
            "table_columns": ["id", "name", "status", "created_by", "created_at"],
            "form_fields": [
                {"name": "name", "label": "Name", "type": "text", "required": True},
                {"name": "description", "label": "Description", "type": "textarea"},
                {"name": "status", "label": "Status", "type": "select",
                 "options": ["Active", "Pending", "Completed", "Archived"]},
            ],
        },
    },
    {
        "id": "generic-datatable",
        "domain": "generic",
        "keywords": [],
        "archetype": "datatable",
        "hints": {
            "table_entity": "records",
            "table_columns": ["id", "name", "status", "created_at"],
            "row_actions": ["View", "Edit", "Delete"],
            "search_placeholder": "Search records…",
            "empty_message": "No records found.",
        },
    },

    # ── Task / Project management (extra archetypes) ─────────────────────────
    {
        "id": "task-management-settings",
        "domain": "task_management",
        "keywords": ["task", "project", "workflow", "settings", "preferences"],
        "archetype": "settings",
        "hints": {
            "sections": ["General", "Notifications", "Integrations", "Team"],
            "form_fields": [
                {"name": "project_name", "label": "Project Name", "type": "text"},
                {"name": "default_assignee", "label": "Default Assignee", "type": "text"},
                {"name": "sprint_length", "label": "Sprint Length (days)", "type": "number"},
                {"name": "notifications", "label": "Email Notifications", "type": "checkbox"},
            ],
        },
    },

    # ── E-commerce (extra archetypes) ────────────────────────────────────────
    {
        "id": "ecommerce-products",
        "domain": "ecommerce",
        "keywords": ["product", "catalog", "inventory", "sku", "variant", "listing"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "products",
            "table_columns": ["id", "name", "sku", "price", "stock", "category", "status"],
            "row_actions": ["Edit", "Duplicate", "Archive"],
            "search_placeholder": "Search products by name or SKU…",
            "empty_message": "No products yet. Add your first product to get started.",
        },
    },
    {
        "id": "ecommerce-fulfillment-kanban",
        "domain": "ecommerce",
        "keywords": ["order", "fulfillment", "shipping", "pick", "pack", "dispatch"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["New Orders", "Processing", "Shipped", "Delivered"],
            "card_fields": ["order_id", "customer", "items", "total"],
            "table_entity": "orders",
        },
    },

    # ── CRM (extra archetypes) ───────────────────────────────────────────────
    {
        "id": "crm-pipeline-kanban",
        "domain": "crm",
        "keywords": ["crm", "pipeline", "deal", "kanban", "stage", "funnel", "opportunity"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["New", "Contacted", "Qualified", "Proposal", "Closed"],
            "card_fields": ["name", "company", "value", "owner"],
            "table_entity": "deals",
        },
    },
    {
        "id": "crm-contacts",
        "domain": "crm",
        "keywords": ["contact", "lead", "prospect", "account", "customer"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "contacts",
            "table_columns": ["id", "name", "company", "email", "phone", "stage", "owner"],
            "row_actions": ["View", "Edit", "Log Call", "Send Email"],
            "search_placeholder": "Search contacts by name, company, or email…",
            "empty_message": "No contacts yet. Import or add your first contact.",
        },
    },

    # ── Analytics (extra) ────────────────────────────────────────────────────
    {
        "id": "analytics-event-log",
        "domain": "analytics",
        "keywords": ["event", "log", "audit", "activity", "tracking", "telemetry"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "events",
            "table_columns": ["id", "event_name", "user", "properties", "timestamp"],
            "row_actions": ["View Details"],
            "search_placeholder": "Filter events by name or user…",
            "empty_message": "No events recorded yet.",
        },
    },

    # ── HR (extra archetypes) ────────────────────────────────────────────────
    {
        "id": "hr-recruiting-kanban",
        "domain": "hr",
        "keywords": ["recruiting", "hiring", "candidate", "applicant", "interview", "offer"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["Applied", "Screening", "Interview", "Offer", "Hired"],
            "card_fields": ["name", "role", "source", "interviewer"],
            "table_entity": "candidates",
        },
    },
    {
        "id": "hr-settings",
        "domain": "hr",
        "keywords": ["hr", "employee", "payroll", "settings", "policy", "benefits"],
        "archetype": "settings",
        "hints": {
            "sections": ["Company", "Leave Policy", "Payroll", "Integrations"],
            "form_fields": [
                {"name": "company_name", "label": "Company Name", "type": "text"},
                {"name": "fiscal_year_start", "label": "Fiscal Year Start", "type": "text"},
                {"name": "default_leave_days", "label": "Default Leave Days", "type": "number"},
                {"name": "payroll_cycle", "label": "Payroll Cycle", "type": "select",
                 "options": ["Weekly", "Bi-weekly", "Monthly"]},
            ],
        },
    },

    # ── Finance (extra archetypes) ────────────────────────────────────────────
    {
        "id": "finance-invoices",
        "domain": "finance",
        "keywords": ["invoice", "bill", "receipt", "payment", "accounts receivable"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "invoices",
            "table_columns": ["invoice_no", "client", "amount", "due_date", "status"],
            "row_actions": ["View", "Send", "Mark Paid", "Download PDF"],
            "search_placeholder": "Search invoices by client or number…",
            "empty_message": "No invoices found. Create your first invoice.",
        },
    },
    {
        "id": "finance-approval-kanban",
        "domain": "finance",
        "keywords": ["invoice", "payment", "approval", "expense", "review", "workflow"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["Draft", "Pending Approval", "Sent", "Paid", "Overdue"],
            "card_fields": ["invoice_no", "client", "amount", "due_date"],
            "table_entity": "invoices",
        },
    },

    # ── Content (extra archetypes) ────────────────────────────────────────────
    {
        "id": "content-editorial-kanban",
        "domain": "content",
        "keywords": ["blog", "editorial", "content", "review", "draft", "publish"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["Ideas", "Writing", "Review", "Scheduled", "Published"],
            "card_fields": ["title", "author", "due_date", "channel"],
            "table_entity": "posts",
        },
    },

    # ── SaaS (extra archetypes) ───────────────────────────────────────────────
    {
        "id": "saas-settings",
        "domain": "saas",
        "keywords": ["saas", "workspace", "account", "billing", "team", "settings", "api key"],
        "archetype": "settings",
        "hints": {
            "sections": ["General", "Team & Permissions", "Billing", "API", "Security"],
            "form_fields": [
                {"name": "workspace_name", "label": "Workspace Name", "type": "text"},
                {"name": "slug", "label": "URL Slug", "type": "text"},
                {"name": "timezone", "label": "Timezone", "type": "select",
                 "options": ["UTC", "America/New_York", "America/Los_Angeles", "Europe/London"]},
                {"name": "plan", "label": "Plan", "type": "select",
                 "options": ["Free", "Starter", "Pro", "Enterprise"]},
            ],
        },
    },

    # ── Support (extra archetypes) ────────────────────────────────────────────
    {
        "id": "support-tickets-kanban",
        "domain": "support",
        "keywords": ["support", "ticket", "incident", "triage", "resolve"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["New", "Triaged", "In Progress", "Waiting", "Resolved"],
            "card_fields": ["subject", "customer", "priority", "agent"],
            "table_entity": "tickets",
        },
    },

    # ── Healthcare / Medical ─────────────────────────────────────────────────
    {
        "id": "healthcare-dashboard",
        "domain": "healthcare",
        "keywords": ["health", "medical", "patient", "doctor", "appointment", "clinic",
                     "hospital", "ehr", "emr", "diagnosis", "prescription", "care"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Total Patients", "Appointments Today", "Active Cases", "Pending Labs"],
            "stat_icons":  ["🏥", "📅", "🩺", "🧪"],
            "recent_title": "Recent Appointments",
            "recent_columns": ["Patient", "Doctor", "Type", "Time"],
            "table_entity": "patients",
            "table_columns": ["id", "name", "dob", "doctor", "last_visit", "status"],
            "form_fields": [
                {"name": "patient_name", "label": "Patient Name", "type": "text", "required": True},
                {"name": "dob", "label": "Date of Birth", "type": "text", "required": True},
                {"name": "phone", "label": "Phone", "type": "tel"},
                {"name": "doctor", "label": "Primary Doctor", "type": "text"},
                {"name": "insurance", "label": "Insurance Provider", "type": "text"},
            ],
        },
    },
    {
        "id": "healthcare-appointments",
        "domain": "healthcare",
        "keywords": ["appointment", "patient", "doctor", "physician", "clinic", "medical", "hospital", "schedule", "visit"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "appointments",
            "table_columns": ["id", "patient", "doctor", "type", "date", "time", "status"],
            "row_actions": ["Confirm", "Reschedule", "Cancel", "Add Notes"],
            "search_placeholder": "Search appointments by patient or doctor…",
            "empty_message": "No appointments scheduled.",
        },
    },
    {
        "id": "healthcare-triage-kanban",
        "domain": "healthcare",
        "keywords": ["patient", "care", "triage", "admit", "discharge", "ward"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["Check-in", "Triage", "With Doctor", "Labs", "Discharge"],
            "card_fields": ["patient_name", "complaint", "doctor", "arrival_time"],
            "table_entity": "patients",
        },
    },

    # ── Education / LMS ──────────────────────────────────────────────────────
    {
        "id": "education-dashboard",
        "domain": "education",
        "keywords": ["course", "student", "learning", "lms", "lesson", "quiz", "grade",
                     "enrollment", "curriculum", "class", "instructor", "education", "school"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Total Students", "Active Courses", "Completion Rate", "Avg Score"],
            "stat_icons":  ["🎓", "📚", "✅", "⭐"],
            "recent_title": "Recent Enrollments",
            "recent_columns": ["Student", "Course", "Progress", "Score"],
            "table_entity": "students",
            "table_columns": ["id", "name", "email", "courses", "progress", "last_active"],
            "form_fields": [
                {"name": "course_name", "label": "Course Name", "type": "text", "required": True},
                {"name": "instructor", "label": "Instructor", "type": "text"},
                {"name": "duration", "label": "Duration (hours)", "type": "number"},
                {"name": "level", "label": "Level", "type": "select",
                 "options": ["Beginner", "Intermediate", "Advanced"]},
                {"name": "description", "label": "Description", "type": "textarea"},
            ],
        },
    },
    {
        "id": "education-courses",
        "domain": "education",
        "keywords": ["course", "lesson", "curriculum", "module", "content", "syllabus"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "courses",
            "table_columns": ["id", "title", "instructor", "students", "rating", "status"],
            "row_actions": ["View", "Edit", "Publish", "Archive"],
            "search_placeholder": "Search courses by title or instructor…",
            "empty_message": "No courses yet. Create your first course to get started.",
        },
    },
    {
        "id": "education-content-kanban",
        "domain": "education",
        "keywords": ["lesson", "assignment", "grading", "review", "publish", "draft"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["Draft", "In Review", "Approved", "Published", "Archived"],
            "card_fields": ["title", "instructor", "module", "due_date"],
            "table_entity": "lessons",
        },
    },

    # ── Real Estate ──────────────────────────────────────────────────────────
    {
        "id": "realestate-dashboard",
        "domain": "realestate",
        "keywords": ["property", "listing", "real estate", "rent", "lease", "tenant",
                     "landlord", "mortgage", "unit", "apartment", "house", "agent",
                     "showing", "offer"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Active Listings", "Properties Sold", "Avg Price", "Pending Offers"],
            "stat_icons":  ["🏠", "✅", "💰", "📋"],
            "recent_title": "Recent Listings",
            "recent_columns": ["Address", "Type", "Price", "Status"],
            "table_entity": "properties",
            "table_columns": ["id", "address", "type", "price", "bedrooms", "status", "agent"],
            "form_fields": [
                {"name": "address", "label": "Address", "type": "text", "required": True},
                {"name": "price", "label": "Price ($)", "type": "number", "required": True},
                {"name": "type", "label": "Property Type", "type": "select",
                 "options": ["House", "Apartment", "Condo", "Commercial", "Land"]},
                {"name": "bedrooms", "label": "Bedrooms", "type": "number"},
                {"name": "bathrooms", "label": "Bathrooms", "type": "number"},
                {"name": "description", "label": "Description", "type": "textarea"},
            ],
        },
    },
    {
        "id": "realestate-listings",
        "domain": "realestate",
        "keywords": ["listing", "property", "mls", "for sale", "for rent"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "listings",
            "table_columns": ["id", "address", "type", "price", "beds", "baths", "status", "agent"],
            "row_actions": ["View", "Edit", "Schedule Showing", "Mark Sold"],
            "search_placeholder": "Search listings by address or city…",
            "empty_message": "No listings found. Add your first property.",
        },
    },
    {
        "id": "realestate-deal-kanban",
        "domain": "realestate",
        "keywords": ["property", "lead", "showing", "offer", "contract", "close"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["Lead", "Showing Scheduled", "Offer Received", "Under Contract", "Closed"],
            "card_fields": ["address", "price", "client", "agent"],
            "table_entity": "deals",
        },
    },

    # ── Logistics / Shipping ─────────────────────────────────────────────────
    {
        "id": "logistics-dashboard",
        "domain": "logistics",
        "keywords": ["shipment", "delivery", "logistics", "freight", "carrier", "tracking",
                     "warehouse", "route", "driver", "fleet", "dispatch", "cargo"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Active Shipments", "Delivered Today", "On Route", "Delayed"],
            "stat_icons":  ["🚛", "✅", "🗺️", "⚠️"],
            "recent_title": "Recent Shipments",
            "recent_columns": ["Tracking #", "Destination", "Status", "ETA"],
            "table_entity": "shipments",
            "table_columns": ["tracking_no", "origin", "destination", "carrier", "status", "eta"],
            "form_fields": [
                {"name": "origin", "label": "Origin", "type": "text", "required": True},
                {"name": "destination", "label": "Destination", "type": "text", "required": True},
                {"name": "carrier", "label": "Carrier", "type": "text"},
                {"name": "weight_kg", "label": "Weight (kg)", "type": "number"},
                {"name": "notes", "label": "Notes", "type": "textarea"},
            ],
        },
    },
    {
        "id": "logistics-fulfillment-kanban",
        "domain": "logistics",
        "keywords": ["shipment", "delivery", "pick", "pack", "dispatch", "in-transit"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["Pending", "Picked", "Packed", "Dispatched", "Delivered"],
            "card_fields": ["tracking_no", "destination", "carrier", "eta"],
            "table_entity": "shipments",
        },
    },

    # ── Inventory / Warehouse ─────────────────────────────────────────────────
    {
        "id": "inventory-dashboard",
        "domain": "inventory",
        "keywords": ["inventory", "stock", "warehouse", "sku", "reorder", "supply chain",
                     "asset", "item", "goods", "bin", "location", "quantity"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Total SKUs", "Low Stock Alerts", "Value on Hand", "Orders Pending"],
            "stat_icons":  ["📦", "⚠️", "💰", "🛒"],
            "recent_title": "Low Stock Alerts",
            "recent_columns": ["Item", "SKU", "Qty on Hand", "Reorder Point"],
            "table_entity": "items",
            "table_columns": ["id", "sku", "name", "category", "qty_on_hand", "reorder_point", "location"],
            "form_fields": [
                {"name": "sku", "label": "SKU", "type": "text", "required": True},
                {"name": "name", "label": "Item Name", "type": "text", "required": True},
                {"name": "category", "label": "Category", "type": "text"},
                {"name": "qty_on_hand", "label": "Quantity on Hand", "type": "number"},
                {"name": "reorder_point", "label": "Reorder Point", "type": "number"},
                {"name": "unit_cost", "label": "Unit Cost ($)", "type": "number"},
            ],
        },
    },
    {
        "id": "inventory-items",
        "domain": "inventory",
        "keywords": ["inventory", "sku", "stock", "item", "product", "warehouse"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "items",
            "table_columns": ["sku", "name", "category", "qty_on_hand", "reorder_point", "location"],
            "row_actions": ["Edit", "Adjust Stock", "View History"],
            "search_placeholder": "Search items by name, SKU, or category…",
            "empty_message": "No inventory items. Add your first item to get started.",
        },
    },

    # ── Restaurant / Food & Beverage ─────────────────────────────────────────
    {
        "id": "restaurant-dashboard",
        "domain": "restaurant",
        "keywords": ["restaurant", "food", "menu", "order", "table", "reservation",
                     "kitchen", "pos", "receipt", "waiter", "delivery", "beverage"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Orders Today", "Revenue Today", "Tables Occupied", "Avg Order Value"],
            "stat_icons":  ["🍽️", "💰", "🪑", "📊"],
            "recent_title": "Active Orders",
            "recent_columns": ["Table", "Items", "Status", "Total"],
            "table_entity": "orders",
            "table_columns": ["order_id", "table", "items", "status", "total", "time"],
            "form_fields": [
                {"name": "item_name", "label": "Menu Item", "type": "text", "required": True},
                {"name": "price", "label": "Price ($)", "type": "number", "required": True},
                {"name": "category", "label": "Category", "type": "select",
                 "options": ["Appetizer", "Main", "Dessert", "Beverage", "Special"]},
                {"name": "description", "label": "Description", "type": "textarea"},
                {"name": "available", "label": "Available", "type": "checkbox"},
            ],
        },
    },
    {
        "id": "restaurant-kitchen-kanban",
        "domain": "restaurant",
        "keywords": ["kitchen", "order", "cook", "prepare", "ready", "serve", "pos"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["New Order", "Preparing", "Ready", "Served", "Completed"],
            "card_fields": ["order_id", "table", "items", "time_placed"],
            "table_entity": "orders",
        },
    },

    # ── Event Management ─────────────────────────────────────────────────────
    {
        "id": "events-dashboard",
        "domain": "events",
        "keywords": ["event", "conference", "meetup", "webinar", "workshop", "ticket",
                     "registration", "attendee", "venue", "speaker", "session"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Upcoming Events", "Total Registrations", "Tickets Sold", "Revenue"],
            "stat_icons":  ["📅", "👥", "🎫", "💰"],
            "recent_title": "Upcoming Events",
            "recent_columns": ["Event", "Date", "Venue", "Attendees"],
            "table_entity": "events",
            "table_columns": ["id", "name", "date", "venue", "capacity", "registered", "status"],
            "form_fields": [
                {"name": "name", "label": "Event Name", "type": "text", "required": True},
                {"name": "date", "label": "Date & Time", "type": "text", "required": True},
                {"name": "venue", "label": "Venue", "type": "text"},
                {"name": "capacity", "label": "Capacity", "type": "number"},
                {"name": "ticket_price", "label": "Ticket Price ($)", "type": "number"},
                {"name": "description", "label": "Description", "type": "textarea"},
            ],
        },
    },
    {
        "id": "events-registrations",
        "domain": "events",
        "keywords": ["registration", "attendee", "ticket", "rsvp", "check-in"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "registrations",
            "table_columns": ["id", "name", "email", "event", "ticket_type", "status", "registered_at"],
            "row_actions": ["View", "Check In", "Cancel", "Resend Ticket"],
            "search_placeholder": "Search registrations by name or email…",
            "empty_message": "No registrations yet for this event.",
        },
    },

    # ── IT / DevOps ──────────────────────────────────────────────────────────
    {
        "id": "devops-dashboard",
        "domain": "devops",
        "keywords": ["ci", "cd", "deploy", "pipeline", "build", "server", "service",
                     "infrastructure", "monitoring", "alert", "incident", "uptime",
                     "kubernetes", "docker", "microservice", "devops"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Services Up", "Active Alerts", "Deploy Success Rate", "Avg Response"],
            "stat_icons":  ["🟢", "🚨", "🚀", "⏱️"],
            "recent_title": "Recent Deployments",
            "recent_columns": ["Service", "Version", "Status", "Deployed At"],
            "table_entity": "deployments",
            "table_columns": ["id", "service", "version", "environment", "status", "deployed_at"],
            "form_fields": [
                {"name": "service", "label": "Service Name", "type": "text", "required": True},
                {"name": "environment", "label": "Environment", "type": "select",
                 "options": ["development", "staging", "production"]},
                {"name": "version", "label": "Version", "type": "text"},
                {"name": "notes", "label": "Release Notes", "type": "textarea"},
            ],
        },
    },
    {
        "id": "devops-incidents-kanban",
        "domain": "devops",
        "keywords": ["incident", "alert", "on-call", "escalation", "resolve", "postmortem"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["Detected", "Investigating", "Mitigating", "Resolved", "Postmortem"],
            "card_fields": ["title", "severity", "service", "owner"],
            "table_entity": "incidents",
        },
    },
    {
        "id": "devops-services",
        "domain": "devops",
        "keywords": ["service", "api", "endpoint", "uptime", "health", "status page"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "services",
            "table_columns": ["name", "environment", "status", "uptime_pct", "last_deploy", "team"],
            "row_actions": ["View Logs", "Restart", "Scale", "Configure"],
            "search_placeholder": "Search services by name or team…",
            "empty_message": "No services registered.",
        },
    },

    # ── Marketing Automation ─────────────────────────────────────────────────
    {
        "id": "marketing-dashboard",
        "domain": "marketing",
        "keywords": ["campaign", "email", "marketing", "automation", "audience", "segment",
                     "click rate", "open rate", "conversion", "ad", "impression", "reach"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Active Campaigns", "Total Reach", "Avg Open Rate", "Conversions"],
            "stat_icons":  ["📣", "👥", "📧", "🎯"],
            "recent_title": "Recent Campaigns",
            "recent_columns": ["Campaign", "Status", "Sent", "Open Rate"],
            "table_entity": "campaigns",
            "table_columns": ["id", "name", "status", "sent", "open_rate", "click_rate", "conversions"],
            "form_fields": [
                {"name": "campaign_name", "label": "Campaign Name", "type": "text", "required": True},
                {"name": "subject", "label": "Subject Line", "type": "text"},
                {"name": "segment", "label": "Audience Segment", "type": "text"},
                {"name": "send_date", "label": "Send Date", "type": "text"},
                {"name": "template", "label": "Template", "type": "select",
                 "options": ["Newsletter", "Promotional", "Transactional", "Re-engagement"]},
            ],
        },
    },
    {
        "id": "marketing-campaigns-kanban",
        "domain": "marketing",
        "keywords": ["campaign", "content", "email", "social", "review", "approve", "launch"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["Planning", "Creating", "Review", "Approved", "Live"],
            "card_fields": ["name", "channel", "audience", "send_date"],
            "table_entity": "campaigns",
        },
    },

    # ── Fitness / Health Tracker ──────────────────────────────────────────────
    {
        "id": "fitness-dashboard",
        "domain": "fitness",
        "keywords": ["fitness", "workout", "exercise", "gym", "training", "nutrition",
                     "calories", "steps", "weight", "progress", "goal", "health", "wellness"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Workouts This Week", "Calories Burned", "Active Minutes", "Goal Progress"],
            "stat_icons":  ["💪", "🔥", "⏱️", "🎯"],
            "recent_title": "Recent Workouts",
            "recent_columns": ["Workout", "Duration", "Calories", "Date"],
            "table_entity": "workouts",
            "table_columns": ["id", "name", "type", "duration_min", "calories", "date"],
            "form_fields": [
                {"name": "workout_name", "label": "Workout Name", "type": "text", "required": True},
                {"name": "type", "label": "Type", "type": "select",
                 "options": ["Strength", "Cardio", "Flexibility", "HIIT", "Sports"]},
                {"name": "duration_min", "label": "Duration (minutes)", "type": "number"},
                {"name": "calories", "label": "Calories Burned", "type": "number"},
                {"name": "notes", "label": "Notes", "type": "textarea"},
            ],
        },
    },
    {
        "id": "fitness-log",
        "domain": "fitness",
        "keywords": ["workout log", "exercise log", "training log", "session", "set", "rep"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "workout_logs",
            "table_columns": ["date", "workout", "duration", "calories", "intensity"],
            "row_actions": ["View Details", "Repeat Workout", "Delete"],
            "search_placeholder": "Search workout history…",
            "empty_message": "No workouts logged yet. Start tracking your first workout!",
        },
    },

    # ── Travel / Booking ─────────────────────────────────────────────────────
    {
        "id": "travel-dashboard",
        "domain": "travel",
        "keywords": ["travel", "booking", "hotel", "flight", "reservation", "trip",
                     "itinerary", "guest", "check-in", "check-out", "room", "tour"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Bookings Today", "Occupancy Rate", "Revenue", "Upcoming Check-ins"],
            "stat_icons":  ["✈️", "🏨", "💰", "📋"],
            "recent_title": "Upcoming Reservations",
            "recent_columns": ["Guest", "Room/Service", "Check-in", "Check-out"],
            "table_entity": "reservations",
            "table_columns": ["id", "guest", "service", "check_in", "check_out", "total", "status"],
            "form_fields": [
                {"name": "guest_name", "label": "Guest Name", "type": "text", "required": True},
                {"name": "email", "label": "Email", "type": "email", "required": True},
                {"name": "check_in", "label": "Check-in Date", "type": "text", "required": True},
                {"name": "check_out", "label": "Check-out Date", "type": "text", "required": True},
                {"name": "room_type", "label": "Room Type", "type": "select",
                 "options": ["Standard", "Deluxe", "Suite", "Presidential"]},
            ],
        },
    },

    # ── Membership / Club ─────────────────────────────────────────────────────
    {
        "id": "membership-dashboard",
        "domain": "membership",
        "keywords": ["member", "membership", "club", "subscription", "tier", "loyalty",
                     "join", "renewal", "expire", "benefit", "badge", "points"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Active Members", "New This Month", "Renewals Due", "Lapsed"],
            "stat_icons":  ["👤", "🆕", "🔔", "😢"],
            "recent_title": "Recent Memberships",
            "recent_columns": ["Member", "Tier", "Joined", "Expires"],
            "table_entity": "members",
            "table_columns": ["id", "name", "email", "tier", "joined_at", "expires_at", "status"],
            "form_fields": [
                {"name": "name", "label": "Full Name", "type": "text", "required": True},
                {"name": "email", "label": "Email", "type": "email", "required": True},
                {"name": "tier", "label": "Membership Tier", "type": "select",
                 "options": ["Basic", "Silver", "Gold", "Platinum"]},
                {"name": "start_date", "label": "Start Date", "type": "text"},
            ],
        },
    },
    {
        "id": "membership-members",
        "domain": "membership",
        "keywords": ["member", "roster", "directory", "list"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "members",
            "table_columns": ["id", "name", "email", "tier", "joined_at", "expires_at", "status"],
            "row_actions": ["View", "Upgrade", "Renew", "Suspend"],
            "search_placeholder": "Search members by name or email…",
            "empty_message": "No members yet. Invite your first member.",
        },
    },

    # ── Survey / Feedback ─────────────────────────────────────────────────────
    {
        "id": "survey-dashboard",
        "domain": "survey",
        "keywords": ["survey", "feedback", "form", "poll", "response", "rating",
                     "nps", "csat", "review", "questionnaire"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Active Surveys", "Total Responses", "Avg Rating", "NPS Score"],
            "stat_icons":  ["📋", "💬", "⭐", "📊"],
            "recent_title": "Recent Responses",
            "recent_columns": ["Respondent", "Survey", "Score", "Date"],
            "table_entity": "surveys",
            "table_columns": ["id", "title", "responses", "avg_score", "status", "created_at"],
            "form_fields": [
                {"name": "survey_title", "label": "Survey Title", "type": "text", "required": True},
                {"name": "description", "label": "Description", "type": "textarea"},
                {"name": "type", "label": "Survey Type", "type": "select",
                 "options": ["NPS", "CSAT", "Product Feedback", "General"]},
                {"name": "close_date", "label": "Close Date", "type": "text"},
            ],
        },
    },

    # ── Legal / Contracts ─────────────────────────────────────────────────────
    {
        "id": "legal-dashboard",
        "domain": "legal",
        "keywords": ["contract", "agreement", "legal", "compliance", "nda", "sla",
                     "clause", "signature", "document", "counsel", "matter"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Active Contracts", "Pending Signature", "Expiring Soon", "Matters Open"],
            "stat_icons":  ["⚖️", "✍️", "⏰", "📁"],
            "recent_title": "Recent Contracts",
            "recent_columns": ["Contract", "Parties", "Status", "Expiry"],
            "table_entity": "contracts",
            "table_columns": ["id", "title", "parties", "type", "status", "start_date", "end_date"],
            "form_fields": [
                {"name": "title", "label": "Contract Title", "type": "text", "required": True},
                {"name": "parties", "label": "Parties", "type": "text"},
                {"name": "type", "label": "Contract Type", "type": "select",
                 "options": ["NDA", "Service Agreement", "Employment", "SLA", "Partnership"]},
                {"name": "start_date", "label": "Start Date", "type": "text"},
                {"name": "end_date", "label": "End Date", "type": "text"},
            ],
        },
    },
    {
        "id": "legal-contracts-kanban",
        "domain": "legal",
        "keywords": ["contract", "draft", "review", "negotiate", "sign", "execute"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["Draft", "Review", "Negotiation", "Pending Signature", "Executed"],
            "card_fields": ["title", "parties", "type", "owner"],
            "table_entity": "contracts",
        },
    },

    # ── IoT / Device Management ───────────────────────────────────────────────
    {
        "id": "iot-dashboard",
        "domain": "iot",
        "keywords": ["device", "sensor", "iot", "telemetry", "firmware", "gateway",
                     "edge", "fleet", "connectivity", "signal", "monitor", "alert"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Devices Online", "Alerts Active", "Avg Battery", "Data Points/hr"],
            "stat_icons":  ["📡", "🚨", "🔋", "📊"],
            "recent_title": "Recent Alerts",
            "recent_columns": ["Device", "Alert Type", "Severity", "Time"],
            "table_entity": "devices",
            "table_columns": ["id", "name", "type", "location", "status", "battery", "last_seen"],
            "form_fields": [
                {"name": "device_name", "label": "Device Name", "type": "text", "required": True},
                {"name": "device_type", "label": "Type", "type": "select",
                 "options": ["Sensor", "Gateway", "Controller", "Camera", "Actuator"]},
                {"name": "location", "label": "Location", "type": "text"},
                {"name": "firmware_version", "label": "Firmware Version", "type": "text"},
            ],
        },
    },
    {
        "id": "iot-devices",
        "domain": "iot",
        "keywords": ["device", "sensor", "endpoint", "fleet", "firmware"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "devices",
            "table_columns": ["id", "name", "type", "location", "status", "battery", "last_seen"],
            "row_actions": ["View Telemetry", "Reboot", "Update Firmware", "Decommission"],
            "search_placeholder": "Search devices by name or location…",
            "empty_message": "No devices registered. Add your first device to get started.",
        },
    },

    # ── Construction / Field Service ──────────────────────────────────────────
    {
        "id": "construction-dashboard",
        "domain": "construction",
        "keywords": ["construction", "project", "site", "contractor", "bid", "permit",
                     "inspection", "schedule", "budget", "rfi", "punch list", "subcontractor"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Active Projects", "On-Schedule", "Budget Variance", "Open RFIs"],
            "stat_icons":  ["🏗️", "✅", "💰", "📋"],
            "recent_title": "Active Projects",
            "recent_columns": ["Project", "Client", "Status", "Completion %"],
            "table_entity": "projects",
            "table_columns": ["id", "name", "client", "budget", "spent", "progress_pct", "status"],
            "form_fields": [
                {"name": "project_name", "label": "Project Name", "type": "text", "required": True},
                {"name": "client", "label": "Client", "type": "text"},
                {"name": "budget", "label": "Budget ($)", "type": "number"},
                {"name": "start_date", "label": "Start Date", "type": "text"},
                {"name": "end_date", "label": "End Date", "type": "text"},
                {"name": "location", "label": "Site Address", "type": "text"},
            ],
        },
    },
    {
        "id": "construction-tasks-kanban",
        "domain": "construction",
        "keywords": ["construction", "punch list", "inspection", "rfi", "work order", "task"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["To Do", "In Progress", "Inspection", "Punch List", "Complete"],
            "card_fields": ["task_name", "assignee", "due_date", "priority"],
            "table_entity": "tasks",
        },
    },

    # ── User profile / auth ───────────────────────────────────────────────────
    {
        "id": "user-profile",
        "domain": "auth",
        "keywords": ["profile", "account", "user", "avatar", "bio", "personal info"],
        "archetype": "settings",
        "hints": {
            "sections": ["Personal Info", "Security", "Notifications", "Connected Accounts"],
            "avatar_field": True,
            "form_fields": [
                {"name": "first_name", "label": "First Name", "type": "text"},
                {"name": "last_name", "label": "Last Name", "type": "text"},
                {"name": "email", "label": "Email", "type": "email"},
                {"name": "phone", "label": "Phone", "type": "tel"},
                {"name": "bio", "label": "Bio", "type": "textarea"},
                {"name": "timezone", "label": "Timezone", "type": "select",
                 "options": ["UTC", "America/New_York", "America/Los_Angeles", "Europe/London"]},
            ],
        },
    },
    {
        "id": "user-login",
        "domain": "auth",
        "keywords": ["login", "signin", "sign in", "authenticate", "password", "credentials"],
        "archetype": "auth",
        "hints": {
            "form_fields": [
                {"name": "email", "label": "Email", "type": "email", "required": True},
                {"name": "password", "label": "Password", "type": "password", "required": True},
            ],
            "social_providers": ["Google", "GitHub", "Microsoft"],
            "show_remember_me": True,
            "show_forgot_password": True,
        },
    },
    {
        "id": "user-onboarding",
        "domain": "auth",
        "keywords": ["onboarding", "signup", "register", "setup", "welcome", "wizard"],
        "archetype": "generic",
        "hints": {
            "steps": ["Account Info", "Company Details", "Team Setup", "Preferences", "Done"],
            "form_fields": [
                {"name": "name", "label": "Full Name", "type": "text", "required": True},
                {"name": "email", "label": "Work Email", "type": "email", "required": True},
                {"name": "company", "label": "Company Name", "type": "text"},
                {"name": "role", "label": "Your Role", "type": "select",
                 "options": ["Founder", "Engineer", "Product", "Designer", "Marketing", "Sales", "Other"]},
                {"name": "team_size", "label": "Team Size", "type": "select",
                 "options": ["Just me", "2-10", "11-50", "51-200", "200+"]},
            ],
        },
    },

    # ── Generic extra archetypes ─────────────────────────────────────────────
    {
        "id": "generic-kanban",
        "domain": "generic",
        "keywords": [],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["To Do", "In Progress", "Review", "Done"],
            "card_fields": ["title", "assignee", "priority", "due_date"],
            "table_entity": "items",
        },
    },
    {
        "id": "generic-settings",
        "domain": "generic",
        "keywords": [],
        "archetype": "settings",
        "hints": {
            "sections": ["General", "Notifications", "Integrations", "Danger Zone"],
            "form_fields": [
                {"name": "name", "label": "Name", "type": "text"},
                {"name": "email", "label": "Email", "type": "email"},
                {"name": "language", "label": "Language", "type": "select",
                 "options": ["English", "Spanish", "French", "German"]},
                {"name": "theme", "label": "Theme", "type": "select",
                 "options": ["Light", "Dark", "System"]},
            ],
        },
    },

    # ── Social / Community ───────────────────────────────────────────────────
    {
        "id": "social-feed",
        "domain": "social",
        "keywords": ["social", "feed", "post", "comment", "like", "follow",
                     "community", "forum", "discussion", "thread"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Posts", "Followers", "Following", "Likes"],
            "stat_icons":  ["📝", "👥", "➕", "❤️"],
            "recent_title": "Recent Posts",
            "recent_columns": ["Post", "Author", "Likes", "Comments", "Posted"],
            "table_entity": "posts",
            "table_columns": ["id", "title", "author", "likes", "comments", "created_at"],
            "empty_message": "No posts yet. Be the first to share something.",
        },
    },
    {
        "id": "social-members",
        "domain": "social",
        "keywords": ["member", "user", "profile", "follow", "community", "social"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "members",
            "table_columns": ["id", "username", "display_name", "followers", "posts", "joined"],
            "row_actions": ["View Profile", "Follow", "Message"],
            "search_placeholder": "Search members by name or username…",
            "empty_message": "No members found.",
        },
    },
    {
        "id": "social-notifications",
        "domain": "social",
        "keywords": ["notification", "alert", "mention", "inbox", "activity", "social"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "notifications",
            "table_columns": ["type", "message", "from", "time", "read"],
            "row_actions": ["Mark Read", "View"],
            "search_placeholder": "Search notifications…",
            "empty_message": "You're all caught up!",
        },
    },

    # ── Blog / CMS ───────────────────────────────────────────────────────────
    {
        "id": "blog-dashboard",
        "domain": "blog",
        "keywords": ["blog", "article", "post", "cms", "content", "publish",
                     "draft", "editor", "writer", "newsletter"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Total Posts", "Published", "Drafts", "Total Views"],
            "stat_icons":  ["📄", "✅", "📝", "👁️"],
            "recent_title": "Recent Articles",
            "recent_columns": ["Title", "Author", "Status", "Views", "Published"],
            "table_entity": "articles",
            "table_columns": ["id", "title", "author", "status", "views", "published_at"],
            "empty_message": "No articles yet. Write your first post.",
        },
    },
    {
        "id": "blog-posts-list",
        "domain": "blog",
        "keywords": ["blog", "post", "article", "draft", "publish", "cms"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "posts",
            "table_columns": ["id", "title", "author", "category", "status", "views", "created_at"],
            "row_actions": ["Edit", "Preview", "Publish", "Delete"],
            "search_placeholder": "Search posts by title or author…",
            "empty_message": "No posts yet. Create your first article.",
        },
    },

    # ── Booking / Reservation ────────────────────────────────────────────────
    {
        "id": "booking-dashboard",
        "domain": "booking",
        "keywords": ["booking", "reservation", "appointment", "schedule", "calendar",
                     "slot", "availability", "book"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Total Bookings", "Today", "Upcoming", "Revenue"],
            "stat_icons":  ["📅", "🗓️", "⏰", "💰"],
            "recent_title": "Recent Bookings",
            "recent_columns": ["Guest", "Service", "Date", "Time", "Status"],
            "table_entity": "bookings",
            "table_columns": ["id", "guest_name", "service", "date", "time", "status", "amount"],
            "empty_message": "No bookings yet.",
        },
    },
    {
        "id": "booking-list",
        "domain": "booking",
        "keywords": ["booking", "reservation", "hospitality", "hotel", "guest", "service"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "bookings",
            "table_columns": ["id", "guest_name", "service", "date", "time", "status", "amount"],
            "row_actions": ["View", "Confirm", "Cancel", "Reschedule"],
            "search_placeholder": "Search bookings by guest or service…",
            "empty_message": "No bookings found for the selected period.",
        },
    },
    {
        "id": "booking-kanban",
        "domain": "booking",
        "keywords": ["booking", "reservation", "appointment", "schedule", "kanban"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["Pending", "Confirmed", "In Progress", "Completed"],
            "card_fields": ["guest", "service", "time", "amount"],
            "table_entity": "bookings",
        },
    },

    # ── Subscription Management ──────────────────────────────────────────────
    {
        "id": "subscription-dashboard",
        "domain": "subscription",
        "keywords": ["subscription", "billing", "plan", "pricing", "mrr",
                     "churn", "revenue", "saas", "renewal"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["MRR", "Active Subs", "Churn Rate", "LTV"],
            "stat_icons":  ["💳", "✅", "📉", "💡"],
            "recent_title": "Recent Subscriptions",
            "recent_columns": ["Customer", "Plan", "Started", "Renewal", "Status"],
            "table_entity": "subscriptions",
            "table_columns": ["id", "customer", "plan", "amount", "started", "renewal", "status"],
            "empty_message": "No active subscriptions.",
        },
    },
    {
        "id": "subscription-list",
        "domain": "subscription",
        "keywords": ["subscription", "plan", "billing", "renewal", "customer"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "subscriptions",
            "table_columns": ["id", "customer", "plan", "amount", "started", "renewal", "status"],
            "row_actions": ["View", "Upgrade", "Cancel", "Refund"],
            "search_placeholder": "Search subscriptions by customer or plan…",
            "empty_message": "No subscriptions found.",
        },
    },

    # ── Gaming / Leaderboard ────────────────────────────────────────────────
    {
        "id": "gaming-dashboard",
        "domain": "gaming",
        "keywords": ["game", "gaming", "player", "score", "leaderboard", "achievement",
                     "level", "quest", "reward", "rank"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Players", "Avg Score", "Sessions Today", "Top Rank"],
            "stat_icons":  ["🎮", "🏆", "📊", "⭐"],
            "recent_title": "Recent Activity",
            "recent_columns": ["Player", "Score", "Level", "Session", "Date"],
            "table_entity": "scores",
            "table_columns": ["rank", "player", "score", "level", "achievements", "last_played"],
            "empty_message": "No scores yet. Start playing to appear here.",
        },
    },
    {
        "id": "gaming-leaderboard",
        "domain": "gaming",
        "keywords": ["leaderboard", "ranking", "top", "score", "player", "game"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "players",
            "table_columns": ["rank", "player", "score", "level", "wins", "losses"],
            "row_actions": ["View Profile", "Challenge"],
            "search_placeholder": "Search players…",
            "empty_message": "No players on the leaderboard yet.",
        },
    },

    # ── Marketplace ──────────────────────────────────────────────────────────
    {
        "id": "marketplace-dashboard",
        "domain": "marketplace",
        "keywords": ["marketplace", "vendor", "seller", "buyer", "listing",
                     "auction", "bid", "product", "gig", "freelance"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Active Listings", "Sales Today", "Buyers", "Revenue"],
            "stat_icons":  ["🛍️", "💰", "👤", "📈"],
            "recent_title": "Recent Transactions",
            "recent_columns": ["Item", "Seller", "Buyer", "Price", "Status"],
            "table_entity": "listings",
            "table_columns": ["id", "title", "seller", "category", "price", "status", "views"],
            "empty_message": "No listings yet. Be the first to sell.",
        },
    },
    {
        "id": "marketplace-listings",
        "domain": "marketplace",
        "keywords": ["listing", "product", "item", "marketplace", "sell", "auction"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "listings",
            "table_columns": ["id", "title", "category", "price", "seller", "status", "created_at"],
            "row_actions": ["View", "Edit", "Promote", "Remove"],
            "search_placeholder": "Search listings by title or category…",
            "empty_message": "No listings found. Try a different search.",
        },
    },

    # ── Food Delivery ────────────────────────────────────────────────────────
    {
        "id": "food-delivery-dashboard",
        "domain": "food_delivery",
        "keywords": ["food", "delivery", "restaurant", "order", "menu", "chef",
                     "courier", "dispatch", "meal", "cuisine"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Orders Today", "Delivered", "Avg Delivery Time", "Revenue"],
            "stat_icons":  ["🍕", "✅", "⏱️", "💰"],
            "recent_title": "Live Orders",
            "recent_columns": ["Order", "Customer", "Items", "Driver", "ETA", "Status"],
            "table_entity": "orders",
            "table_columns": ["id", "customer", "items", "total", "driver", "eta", "status"],
            "empty_message": "No active orders right now.",
        },
    },
    {
        "id": "food-delivery-kanban",
        "domain": "food_delivery",
        "keywords": ["food", "delivery", "order", "kitchen", "dispatch", "courier"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["New", "Accepted", "Preparing", "Out for Delivery", "Delivered"],
            "card_fields": ["order_id", "items", "customer", "address"],
            "table_entity": "orders",
        },
    },
    {
        "id": "food-delivery-orders",
        "domain": "food_delivery",
        "keywords": ["order", "delivery", "food", "customer", "driver", "restaurant", "courier", "meal"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "orders",
            "table_columns": ["id", "customer", "restaurant", "items", "total", "driver", "eta", "status"],
            "row_actions": ["View", "Assign Driver", "Mark Delivered", "Cancel"],
            "search_placeholder": "Search orders by customer or restaurant…",
            "empty_message": "No orders yet.",
        },
    },
    {
        "id": "food-delivery-menu",
        "domain": "food_delivery",
        "keywords": ["menu", "item", "dish", "food", "cuisine", "category"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "menu items",
            "table_columns": ["id", "name", "category", "price", "available", "prep_time"],
            "row_actions": ["Edit", "Toggle Available", "Delete"],
            "search_placeholder": "Search menu items…",
            "empty_message": "No menu items. Add your first dish.",
        },
    },

    # ── Property Management ──────────────────────────────────────────────────
    {
        "id": "property-dashboard",
        "domain": "property_management",
        "keywords": ["property", "tenant", "lease", "rent", "unit", "landlord",
                     "maintenance", "building", "apartment"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Properties", "Occupied Units", "Open Requests", "Monthly Rent"],
            "stat_icons":  ["🏢", "🔑", "🔧", "💰"],
            "recent_title": "Recent Maintenance Requests",
            "recent_columns": ["Unit", "Tenant", "Issue", "Priority", "Status"],
            "table_entity": "properties",
            "table_columns": ["id", "address", "unit", "tenant", "rent", "lease_end", "status"],
            "empty_message": "No properties added yet.",
        },
    },
    {
        "id": "property-tenants",
        "domain": "property_management",
        "keywords": ["tenant", "renter", "lease", "property", "unit", "apartment"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "tenants",
            "table_columns": ["id", "name", "unit", "email", "phone", "lease_start", "lease_end", "rent"],
            "row_actions": ["View", "Send Notice", "Renew Lease", "Evict"],
            "search_placeholder": "Search tenants by name or unit…",
            "empty_message": "No tenants found.",
        },
    },
    {
        "id": "property-maintenance",
        "domain": "property_management",
        "keywords": ["maintenance", "repair", "ticket", "request", "property", "tenant"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["Reported", "Assigned", "In Progress", "Resolved"],
            "card_fields": ["unit", "issue", "tenant", "priority"],
            "table_entity": "requests",
        },
    },

    # ── Nonprofit / Donations ────────────────────────────────────────────────
    {
        "id": "nonprofit-dashboard",
        "domain": "nonprofit",
        "keywords": ["nonprofit", "donation", "donor", "fundraising", "charity",
                     "volunteer", "campaign", "grant", "impact"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Total Raised", "Donors", "Active Campaigns", "Goal %"],
            "stat_icons":  ["💝", "👥", "🎯", "📊"],
            "recent_title": "Recent Donations",
            "recent_columns": ["Donor", "Amount", "Campaign", "Date"],
            "table_entity": "donations",
            "table_columns": ["id", "donor_name", "amount", "campaign", "date", "status"],
            "empty_message": "No donations yet. Share your campaign to get started.",
        },
    },
    {
        "id": "nonprofit-campaigns",
        "domain": "nonprofit",
        "keywords": ["campaign", "fundraising", "goal", "nonprofit", "charity"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "campaigns",
            "table_columns": ["id", "name", "goal", "raised", "donors", "start", "end", "status"],
            "row_actions": ["View", "Edit", "Share", "Close"],
            "search_placeholder": "Search campaigns…",
            "empty_message": "No campaigns found. Create your first fundraiser.",
        },
    },

    # ── Travel (expanded) ────────────────────────────────────────────────────
    {
        "id": "travel-dashboard-v2",
        "domain": "travel",
        "keywords": ["travel", "trip", "vacation", "flight", "hotel", "itinerary",
                     "destination", "tour", "passport", "visa"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Upcoming Trips", "Destinations Visited", "Miles Traveled", "Saved Trips"],
            "stat_icons":  ["✈️", "🌍", "📏", "🔖"],
            "recent_title": "Upcoming Itineraries",
            "recent_columns": ["Destination", "Depart", "Return", "Travelers", "Status"],
            "table_entity": "trips",
            "table_columns": ["id", "destination", "depart_date", "return_date", "travelers", "budget", "status"],
            "empty_message": "No trips planned. Start your next adventure.",
        },
    },
    {
        "id": "travel-itinerary",
        "domain": "travel",
        "keywords": ["itinerary", "trip", "booking", "travel", "flight", "hotel", "tour"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "bookings",
            "table_columns": ["id", "type", "destination", "date", "confirmation", "cost", "status"],
            "row_actions": ["View", "Download", "Cancel"],
            "search_placeholder": "Search bookings…",
            "empty_message": "No bookings found for this trip.",
        },
    },

    # ── Survey / Forms ───────────────────────────────────────────────────────
    {
        "id": "survey-dashboard-v2",
        "domain": "survey",
        "keywords": ["survey", "form", "questionnaire", "poll", "response", "feedback",
                     "nps", "quiz", "vote"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Surveys", "Total Responses", "Avg Completion", "NPS Score"],
            "stat_icons":  ["📋", "📊", "✅", "⭐"],
            "recent_title": "Recent Responses",
            "recent_columns": ["Survey", "Respondent", "Score", "Completed", "Date"],
            "table_entity": "surveys",
            "table_columns": ["id", "title", "responses", "completion_rate", "avg_score", "created_at"],
            "empty_message": "No surveys yet. Create your first survey.",
        },
    },
    {
        "id": "survey-responses",
        "domain": "survey",
        "keywords": ["response", "answer", "submission", "survey", "form", "respondent"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "responses",
            "table_columns": ["id", "respondent", "survey", "score", "completed_at", "status"],
            "row_actions": ["View", "Export", "Delete"],
            "search_placeholder": "Search responses…",
            "empty_message": "No responses collected yet.",
        },
    },
    {
        "id": "survey-kanban",
        "domain": "survey",
        "keywords": ["survey", "form", "workflow", "review", "publish"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["Draft", "Under Review", "Published", "Archived"],
            "card_fields": ["title", "responses", "completion_rate"],
            "table_entity": "surveys",
        },
    },

    # ── Crypto / Trading ─────────────────────────────────────────────────────
    {
        "id": "crypto-dashboard",
        "domain": "crypto",
        "keywords": ["crypto", "bitcoin", "ethereum", "blockchain", "wallet", "token",
                     "defi", "nft", "trading", "portfolio", "exchange"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Portfolio Value", "24h Change", "Total Assets", "P&L"],
            "stat_icons":  ["💎", "📈", "🪙", "💹"],
            "recent_title": "Recent Transactions",
            "recent_columns": ["Asset", "Type", "Amount", "Price", "Total", "Date"],
            "table_entity": "assets",
            "table_columns": ["asset", "symbol", "quantity", "price", "value", "change_24h"],
            "empty_message": "No assets in portfolio. Add your first trade.",
        },
    },
    {
        "id": "crypto-transactions",
        "domain": "crypto",
        "keywords": ["transaction", "trade", "swap", "transfer", "crypto", "wallet"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "transactions",
            "table_columns": ["id", "type", "asset", "amount", "price", "total", "fee", "date"],
            "row_actions": ["View", "Export"],
            "search_placeholder": "Search transactions by asset or type…",
            "empty_message": "No transactions found.",
        },
    },

    # ── LMS / E-Learning ─────────────────────────────────────────────────────
    {
        "id": "lms-dashboard",
        "domain": "lms",
        "keywords": ["lms", "learning", "course", "lesson", "student", "instructor",
                     "curriculum", "quiz", "certificate", "enrollment", "e-learning", "elearning"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Enrolled", "Completed", "In Progress", "Avg Score"],
            "stat_icons":  ["📚", "🎓", "▶️", "⭐"],
            "recent_title": "Recent Enrollments",
            "recent_columns": ["Student", "Course", "Progress", "Score", "Enrolled"],
            "table_entity": "courses",
            "table_columns": ["id", "title", "instructor", "students", "duration", "rating", "status"],
            "empty_message": "No courses published yet.",
        },
    },
    {
        "id": "lms-students",
        "domain": "lms",
        "keywords": ["student", "learner", "enrollment", "lms", "course", "progress"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "students",
            "table_columns": ["id", "name", "email", "courses_enrolled", "completed", "avg_score", "joined"],
            "row_actions": ["View", "Message", "Unenroll"],
            "search_placeholder": "Search students by name or email…",
            "empty_message": "No students enrolled yet.",
        },
    },
    {
        "id": "lms-progress-kanban",
        "domain": "lms",
        "keywords": ["course", "module", "lesson", "progress", "kanban", "lms"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["Not Started", "In Progress", "Under Review", "Completed"],
            "card_fields": ["title", "student", "due_date", "score"],
            "table_entity": "assignments",
        },
    },

    # ── Fleet / Transportation ───────────────────────────────────────────────
    {
        "id": "fleet-dashboard",
        "domain": "fleet",
        "keywords": ["fleet", "vehicle", "driver", "route", "dispatch", "gps",
                     "truck", "van", "transportation", "shipment", "tracking"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Active Vehicles", "On Route", "Idle", "Miles Today"],
            "stat_icons":  ["🚛", "🛣️", "⏸️", "📏"],
            "recent_title": "Active Dispatches",
            "recent_columns": ["Vehicle", "Driver", "Route", "Status", "ETA"],
            "table_entity": "vehicles",
            "table_columns": ["id", "plate", "driver", "route", "status", "fuel", "mileage"],
            "empty_message": "No vehicles in fleet.",
        },
    },
    {
        "id": "fleet-vehicles",
        "domain": "fleet",
        "keywords": ["vehicle", "driver", "fleet", "truck", "route", "plate", "fuel", "mileage"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "vehicles",
            "table_columns": ["id", "plate", "type", "driver", "route", "status", "fuel", "mileage"],
            "row_actions": ["Assign Driver", "View Route", "Service Record", "Retire"],
            "search_placeholder": "Search vehicles by plate or driver…",
            "empty_message": "No vehicles in fleet.",
        },
    },
    {
        "id": "fleet-drivers",
        "domain": "fleet",
        "keywords": ["driver", "fleet", "route", "delivery", "truck", "dispatch", "license"],
        "archetype": "datatable",
        "hints": {
            "table_entity": "drivers",
            "table_columns": ["id", "name", "license", "vehicle", "route", "status", "trips_today"],
            "row_actions": ["Assign Vehicle", "View Schedule", "Message", "Deactivate"],
            "search_placeholder": "Search drivers by name or license…",
            "empty_message": "No drivers found.",
        },
    },
    {
        "id": "fleet-dispatch-kanban",
        "domain": "fleet",
        "keywords": ["dispatch", "route", "vehicle", "driver", "fleet", "delivery"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["Scheduled", "Dispatched", "En Route", "Delivered"],
            "card_fields": ["vehicle", "driver", "destination", "load"],
            "table_entity": "dispatches",
        },
    },

    # ── Patient / Clinic ─────────────────────────────────────────────────────
    {
        "id": "clinic-kanban",
        "domain": "healthcare",
        "keywords": ["patient", "clinic", "appointment", "doctor", "nurse", "triage", "queue"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["Check-In", "Waiting", "In Consultation", "Discharged"],
            "card_fields": ["patient", "complaint", "doctor", "wait_time"],
            "table_entity": "patients",
        },
    },

    # ── Job Board / Hiring ───────────────────────────────────────────────────
    {
        "id": "hiring-dashboard",
        "domain": "hiring",
        "keywords": ["job", "hiring", "candidate", "recruiter", "applicant", "interview",
                     "offer", "position", "opening", "ats"],
        "archetype": "dashboard",
        "hints": {
            "stat_labels": ["Open Positions", "Applicants", "Interviews Scheduled", "Hires This Month"],
            "stat_icons":  ["📋", "👤", "📅", "🎉"],
            "recent_title": "Recent Applications",
            "recent_columns": ["Candidate", "Position", "Stage", "Applied", "Score"],
            "table_entity": "candidates",
            "table_columns": ["id", "name", "position", "email", "stage", "score", "applied_at"],
            "empty_message": "No applications yet.",
        },
    },
    {
        "id": "hiring-pipeline-kanban",
        "domain": "hiring",
        "keywords": ["hiring", "ats", "pipeline", "stage", "candidate", "interview"],
        "archetype": "kanban",
        "hints": {
            "column_labels": ["Applied", "Phone Screen", "Interview", "Offer", "Hired"],
            "card_fields": ["name", "position", "score", "applied_date"],
            "table_entity": "candidates",
        },
    },
]
