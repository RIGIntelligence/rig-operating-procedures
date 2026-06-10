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
]
