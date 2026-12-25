"""Viswik Chatbot Knowledge Base & Intent Matcher."""

KB_ENTRIES = [
    {
        "keywords": ["refund", "cancel", "cancellation", "money back", "fee refund", "return payment", "chargeback"],
        "answer": (
            "Fee & Refund Policy (also included inside our Privacy Policy page): "
            "1) Before Work Starts: If you cancel before development begins, your advance fee for development may be refunded after deducting transaction or third-party processing charges. "
            "2) Completed Milestones: Because custom engineering requires dedicated time, completed, delivered, or approved milestones are non-refundable. Remaining unstarted milestones may be cancelled in writing. "
            "3) Third-Party Costs: Payments for domain names, hosting, SSL certificates, paid APIs, plugins, ad spend, or external subscriptions are non-refundable per provider rules. "
            "4) Processing Time: Approved refunds are returned to the original payment method within 5–7 business days. "
            "For billing or refund requests, email viswiksoftware@gmail.com or call +91 99318 22789 / +91 99054 98038."
        ),
    },
    {
        "keywords": ["privacy", "privacy policy", "data policy", "personal data", "gdpr", "cookies", "children", "delete my data", "policy"],
        "answer": (
            "Privacy Policy Summary (full details on our Privacy Policy page): "
            "1) What We Collect: Contact details (name, email, phone, company/college, PDF resume if applying), basic usage data, device/browser details, and optional location only when enabled. "
            "2) How We Use It: To respond to enquiries, deliver/improve our services, secure our platform, and send updates only with your consent. "
            "3) Sharing: We never sell your personal data. Limited info is shared only with trusted hosting, payment, or analytics partners bound by confidentiality. "
            "4) Security & Rights: Protected with encryption, firewalls, secure servers, and restricted access. You can access, edit, delete your data, or opt out anytime. "
            "5) Children: We do not knowingly collect data from anyone under 18. The latest revision date is always shown at the top of the Privacy Policy page."
        ),
    },
    {
        "keywords": ["terms", "condition", "terms and condition", "t&c", "agreement", "legal", "liability", "ownership", "ip transfer"],
        "answer": (
            "Terms & Conditions Summary (full details on our Terms & Conditions page): "
            "1) Scope: Services are delivered strictly as agreed in the project proposal. "
            "2) Pricing & Hosting: Development pricing is quoted upfront; third-party domain, hosting, and cloud charges are billed separately unless stated otherwise. "
            "3) Client Responsibilities: Timely requirements, content, feedback, and approvals keep delivery on schedule. "
            "4) IP & Confidentiality: Upon full payment, agreed custom deliverables transfer to the client. All confidential, business, and patent ideas stay strictly private. "
            "5) Liability: Viswik is not liable for indirect losses, third-party hosting outages, or post-handover misuse. Questions? Email viswiksoftware@gmail.com."
        ),
    },
    {
        "keywords": ["price", "cost", "rate", "charge", "pricing", "inr", "rupees", "budget", "hosting", "quote", "fee"],
        "answer": (
            "Viswik Pricing Details: "
            "Every project—whether a business website, mobile app, ERP/CRM system, SEO, social media campaign, UI/UX design, or custom software—is quoted transparently upfront based on exact features, integrations, and timeline with zero hidden fees. "
            "Third-party domain, hosting, SSL, or paid API charges are billed separately unless included in your proposal. "
            "Call/WhatsApp +91 99318 22789 / +91 99054 98038 or email viswiksoftware@gmail.com for a custom quote."
        ),
    },
    {
        "keywords": ["service", "build", "make", "offer", "provide", "do you do", "software", "website", "app", "erp", "crm", "seo", "social media", "ui/ux", "ui ux", "design", "project management"],
        "answer": (
            "Services Provided by Viswik: "
            "We offer end-to-end IT solutions including Web Development (responsive, SEO-ready websites & portals), App Development (fast, secure Android/iOS/cross-platform mobile apps), ERP Solutions (workflows, billing, HR & real-time insights), CRM Solutions (leads, sales automation & pipelines), SEO (ranking higher on Google & organic traffic), Social Media Marketing (engaging campaigns & brand growth), UI/UX Design (wireframes, Figma prototypes & clean interfaces), Project Management (planning, milestones & on-time delivery), Hardware/IoT & Robotics, Student & Patent-Ready R&D, Maintenance & Support, etc. "
            "Tell us your exact requirement—we can combine any of these into a custom solution."
        ),
    },
    {
        "keywords": ["tech", "technology", "technologies", "stack", "language", "framework", "django", "python", "html", "css", "javascript", "react", "flutter", "node", "database", "sqlite", "postgres", "mysql", "docker", "figma", "arduino"],
        "answer": (
            "Technologies We Build With: "
            "We work across a wide range of modern tools depending on each project's needs, including Python, Django, FastAPI, HTML5, CSS3, JavaScript, TypeScript, React, Node.js, Bootstrap, Tailwind CSS, Flutter, Android, PostgreSQL, MySQL, SQLite, Redis, Docker, Git, GitHub, Linux, Arduino/IoT, Figma, Google SEO & Analytics, etc. "
            "We are not limited to one stack—we pick the best technology for your performance, budget, and scalability goals."
        ),
    },
    {
        "keywords": ["client", "who do you serve", "customer", "whom", "serve", "partner", "startup", "business owner", "professional"],
        "answer": (
            "Clients We Work With: "
            "Viswik serves a wide range of clients, including Students & Academic Researchers (final-year & patent-ready PoCs with walkthroughs), Startups & SMEs, Established Businesses & Enterprises, Working Professionals (doctors, consultants, engineers, educators), NGOs & Non-Profits, and Government / Semi-Government Institutions, etc. "
            "Every client receives clear planning, direct one-on-one communication, and dedicated handover support."
        ),
    },
    {
        "keywords": ["industry", "industries", "sector", "sectors", "field", "fields", "education", "healthcare", "ecommerce", "e-commerce", "manufacturing", "telecom", "government", "robotics", "automation", "ngo", "non-profit", "nonprofit"],
        "answer": (
            "Sectors & Fields We Serve: "
            "We work across Education & Academic, Business & Enterprises, Information Technology, E-Commerce & Retail, Manufacturing & Industry, Healthcare & Clinics, Telecom & Networking, Government & Semi-Government, Robotics Engineering, Process Automation, Research & Development, NGOs & Non-Profits, etc. "
            "Working in another domain like agriculture, logistics, finance, or media? We adapt to your workflow and build specifically for it."
        ),
    },
    {
        "keywords": ["how long", "take to build", "timeline", "time", "days", "week", "deadline", "fast", "delivery", "static", "dynamic", "schedule", "stages", "process"],
        "answer": (
            "Project Timeline & 6-Stage Process: "
            "Static Website: 2–5 days | Dynamic Website / Admin Panel: 1–2 weeks | Custom Web App / E-Commerce: 2–4 weeks | Mobile Apps, ERP & CRM Systems: 3–6+ weeks | Complex / Patent-Ready R&D: 4+ weeks. "
            "Every project follows 6 clear stages: 1) Discovery, 2) Proposal, 3) Blueprint, 4) Development, 5) Testing & QA, and 6) Deployment & Maintenance."
        ),
    },
    {
        "keywords": ["career", "job", "internship", "hiring", "vacancy", "open position", "apply", "work from home", "wfh", "resume", "salary"],
        "answer": (
            "Careers at Viswik: "
            "Our current open role is a Work From Home Software Sales and Marketing Intern position (durations: 45 Days, 2 Months, 3 Months, or 6 Months; posted 12-24-2026). "
            "Perks include a Certificate, LOR, and performance-based full-time conversion up to 8 LPA with Health Insurance, PF, and company-sponsored All-India travel. "
            "Apply on our Careers page by uploading your PDF resume (max 200 KB)."
        ),
    },
    {
        "keywords": ["patent", "ip", "intellectual", "research", "poc", "prototype", "nda", "confidential", "novel"],
        "answer": (
            "Yes! Viswik builds Patent-Ready Proof-of-Concept (PoC) software, hardware, and integrated systems with architecture diagrams, technical documentation, demo preparation, and strict NDA/IP-safe workflows so your ideas stay completely confidential."
        ),
    },
    {
        "keywords": ["student", "college", "final year", "academic", "thesis", "assignment"],
        "answer": (
            "We help students and research scholars with final-year software, web, mobile, IoT, and robotics projects—complete with clean explained source code, documentation, wiring/architecture diagrams, and a step-by-step walkthrough so you can present confidently."
        ),
    },
    {
        "keywords": ["maintenance", "support", "update", "bug", "fix", "backup", "after", "deploy"],
        "answer": (
            "Yes, we provide ongoing maintenance and post-launch support: regular updates, bug fixes, feature upgrades, database backups and tuning, security checks, hosting assistance, and hardware troubleshooting/recalibration as needed."
        ),
    },
    {
        "keywords": ["contact", "phone", "call", "email", "whatsapp", "reach", "talk", "meet", "anytime", "number", "mobile"],
        "answer": (
            "You can contact Viswik anytime! "
            "Email: viswiksoftware@gmail.com | Phone / WhatsApp: +91 99318 22789, +91 99054 98038 | "
            "Meetings: Mon–Sat, 9:00 AM – 8:00 PM (book right from our website). "
            "You can also submit your requirement on the Contact page."
        ),
    },
    {
        "keywords": ["security", "secure", "safe", "attack", "hack", "csrf", "xss", "sql", "login", "encryption"],
        "answer": (
            "Security is built into every Viswik project: encrypted connections, CSRF protection, parameterized database queries, input sanitization, secure session cookies, firewalls, role-based access control, and rate limiting."
        ),
    },
    {
        "keywords": ["hello", "hi", "hey", "namaste", "good morning", "good evening"],
        "answer": (
            "Hello! Welcome to Viswik. How can I help you today? "
            "Ask me about our services, technologies, clients, sectors we serve, timelines, pricing, Terms & Conditions, Privacy Policy, Fee & Refund Policy, or Careers."
        ),
    },
]


def get_chatbot_reply(query: str) -> str:
    text = (query or "").strip().lower()
    if not text:
        return "Please type a question, or click FAQ / Contact above."

    best_score = 0
    best_answer = None

    for entry in KB_ENTRIES:
        score = sum(len(kw.split()) * 2 if " " in kw else 1 for kw in entry["keywords"] if kw in text)
        if score > best_score:
            best_score = score
            best_answer = entry["answer"]

    if best_answer and best_score > 0:
        return best_answer

    return (
        "Thanks for asking! Viswik builds custom software, websites, apps, ERP/CRM, and digital solutions tailored to your goals. "
        "For your specific requirement, please click 'Contact' above, email viswiksoftware@gmail.com, or call/WhatsApp +91 99318 22789 / +91 99054 98038 anytime."
    )
