"""Built-in knowledge: skills, role families, seniority words and places.

Everything here is plain data so it is easy to extend with a pull request.

Skill aliases are matched case-insensitively on word boundaries. An alias that
starts with "=" is matched case-sensitively (for short names such as "Go" or
"R" that would otherwise match ordinary English words).
"""

# --------------------------------------------------------------------- skills
# canonical name -> aliases (the canonical name itself is always an alias)
SKILLS = {
    # programming languages
    "python": ["python3"], "java": ["core java", "java 8", "java 17"], "javascript": ["js", "es6", "ecmascript"],
    "typescript": ["ts"], "c": ["=C"], "c++": ["cpp"], "c#": ["csharp", "c sharp"], "go": ["golang", "=Go"],
    "rust": [], "kotlin": [], "swift": ["swiftui"], "objective-c": [], "ruby": [], "php": [], "scala": [],
    "r": ["=R", "rstudio", "tidyverse", "ggplot2", "dplyr"], "matlab": [], "perl": [], "dart": [],
    "elixir": [], "haskell": [], "lua": [], "julia": [], "bash": ["shell scripting", "shell script"],
    "sql": ["t-sql", "pl/sql", "plsql"], "solidity": [], "verilog": ["systemverilog"], "vhdl": [],
    "assembly": [], "cobol": [], "vba": ["excel vba"],
    # web / frontend
    "html": ["html5"], "css": ["css3", "scss", "sass", "less"], "react": ["react.js", "reactjs"],
    "next.js": ["nextjs"], "vue": ["vue.js", "vuejs", "nuxt"], "angular": ["angularjs"], "svelte": [],
    "redux": [], "tailwind": ["tailwindcss", "tailwind css"], "webpack": ["vite"], "jquery": [],
    "web accessibility": ["accessibility", "wcag", "a11y"], "responsive design": [],
    # backend / frameworks
    "node.js": ["node", "nodejs"], "express": ["express.js", "expressjs"], "nestjs": [],
    "django": [], "flask": [], "fastapi": [], "spring": ["spring framework", "spring mvc"],
    "spring boot": ["spring-boot", "springboot"], "hibernate": ["jpa"], "jdbc": [], "servlets": ["servlet", "jsp"],
    "rails": ["ruby on rails"], "laravel": [], ".net": ["dotnet", "asp.net", ".net core"],
    "rest api": ["=REST", "restful", "rest apis", "restful api", "restful apis"], "graphql": [], "grpc": [],
    "microservices": ["microservice"], "distributed systems": ["distributed system", "distributed computing"],
    "system design": [], "websockets": ["websocket"], "oauth": ["jwt", "oauth2"],
    "kafka": ["apache kafka"], "rabbitmq": [], "celery": [],
    # mobile
    "android": [], "ios": [], "react native": [], "flutter": [], "jetpack compose": [],
    # data stores
    "postgresql": ["postgres"], "mysql": [], "mongodb": ["mongo"], "redis": [], "sqlite": [],
    "oracle": ["oracle db"], "sql server": ["mssql"], "dynamodb": [], "cassandra": [],
    "elasticsearch": ["opensearch", "elastic search"], "snowflake": [], "bigquery": [], "redshift": [],
    "databricks": [],
    # cloud / devops
    "aws": ["amazon web services", "ec2", "aws lambda"], "gcp": ["google cloud", "google cloud platform"],
    "azure": ["microsoft azure"], "docker": ["containerization", "containerized"], "kubernetes": ["k8s", "eks", "gke", "aks"],
    "terraform": ["infrastructure as code", "iac"], "ansible": [], "helm": [], "jenkins": [],
    "ci/cd": ["cicd", "ci cd", "continuous integration", "continuous delivery", "continuous deployment",
              "github actions", "gitlab ci"],
    "linux": ["unix"], "git": ["github", "gitlab", "bitbucket"], "prometheus": ["grafana"],
    "observability": ["datadog", "new relic", "opentelemetry", "observability tooling"], "sre": ["site reliability"],
    "networking": ["computer networks", "tcp/ip", "dns"], "serverless": [],
    # testing / qa
    "playwright": [], "selenium": [], "cypress": [], "jest": [], "pytest": [], "junit": [],
    "test automation": ["automation testing", "automated testing", "automated tests"],
    "manual testing": [], "api testing": ["postman"], "performance testing": ["jmeter", "load testing"],
    "qa": ["quality assurance"], "tdd": ["test-driven development", "test driven development"],
    # security
    "cybersecurity": ["cyber security", "information security", "infosec"], "penetration testing": ["pentesting", "pen testing"],
    "siem": ["splunk"], "soc": ["security operations"], "iam": ["identity and access management"],
    "cryptography": ["encryption"], "owasp": [], "vulnerability management": [], "incident response": [],
    "network security": ["firewall", "firewalls"], "threat modeling": [],
    # data / ml / ai
    "machine learning": ["ml"], "deep learning": [], "nlp": ["natural language processing"],
    "computer vision": ["opencv"], "llm": ["llms", "large language models", "generative ai", "genai", "gen ai"],
    "rag": ["retrieval augmented generation", "retrieval-augmented generation"],
    "pytorch": [], "tensorflow": ["keras"], "scikit-learn": ["sklearn", "scikit learn"],
    "pandas": [], "numpy": [], "spark": ["pyspark", "apache spark"], "hadoop": [], "airflow": [],
    "dbt": [], "etl": ["elt", "data pipelines", "data pipeline"], "data warehousing": ["data warehouse"],
    "statistics": ["statistical analysis", "statistical modeling", "hypothesis testing"], "a/b testing": ["ab testing", "experimentation"],
    "data visualization": ["data viz"], "tableau": [], "power bi": ["powerbi"], "looker": [],
    "excel": ["microsoft excel", "ms excel", "spreadsheets", "pivot tables", "vlookup"],
    "data analysis": ["data analytics"], "mlops": ["mlflow", "kubeflow"], "xai": ["explainable ai"],
    "hugging face": ["huggingface", "transformers"], "time series": ["forecasting"],
    "jupyter": [], "ai": ["artificial intelligence"],
    # blockchain
    "blockchain": [], "web3": [], "ethereum": [], "smart contracts": ["smart contract"],
    # cs fundamentals
    "data structures": ["dsa", "data structures and algorithms", "data structures & algorithms"],
    "algorithms": [], "oop": ["object-oriented programming", "object oriented programming", "object-oriented"],
    "operating systems": [], "dbms": ["database management"], "multithreading": ["concurrency"],
    # embedded / hardware / other engineering
    "embedded systems": ["embedded software", "embedded c", "firmware"], "rtos": ["freertos"], "microcontrollers": ["arduino", "stm32", "raspberry pi"],
    "pcb design": ["altium", "kicad"], "fpga": [], "iot": ["internet of things"], "robotics": ["ros"],
    "autocad": [], "solidworks": [], "cad": ["catia", "creo", "fusion 360"], "ansys": ["fea", "finite element"],
    "plc": ["scada"], "six sigma": ["lean manufacturing", "lean six sigma"], "quality control": [],
    # design
    "figma": [], "sketch": [], "adobe xd": [], "photoshop": ["adobe photoshop"], "illustrator": ["adobe illustrator"],
    "indesign": ["adobe indesign"], "after effects": [], "premiere pro": ["video editing", "final cut"],
    "ui design": ["user interface design", "visual design", "interface design"],
    "ux design": ["ux", "ux/ui", "ui/ux", "user experience design"], "user research": ["usability testing", "user interviews", "ux research"],
    "wireframing": ["wireframes", "wireframe"], "prototyping": ["prototypes"], "design systems": ["design system"],
    "interaction design": [], "information architecture": [], "branding": ["brand identity", "brand design"],
    "typography": [], "motion design": ["motion graphics", "animation"], "3d modeling": ["blender", "autodesk maya", "3ds max", "cinema 4d"],
    "illustration": [], "canva": [],
    # product / project
    "product management": ["product roadmap", "product strategy"], "roadmapping": ["product roadmaps", "roadmap planning"],
    "agile": ["scrum", "kanban", "sprint planning"], "jira": ["confluence"],
    "project management": ["pmp", "prince2"], "stakeholder management": ["stakeholder communication", "cross-functional stakeholders"],
    "requirements gathering": ["user stories", "prd", "business requirements"], "okrs": ["kpis", "okr"],
    "go-to-market": ["gtm", "go to market", "product launch", "product launches"],
    "budgeting": ["budget management", "forecasting budgets"], "risk management": ["risk analysis", "risk assessment"],
    "business analysis": ["business analyst"], "process improvement": ["process optimization"],
    # marketing / content
    "digital marketing": ["online marketing"], "seo": ["search engine optimization"], "sem": ["ppc", "paid search", "search engine marketing"],
    "google ads": ["adwords"], "meta ads": ["facebook ads", "instagram ads", "paid social"],
    "google analytics": ["ga4"], "social media marketing": ["social media", "social media management"],
    "content marketing": ["content strategy"], "email marketing": ["mailchimp", "klaviyo", "marketing automation"],
    "copywriting": ["copy writing"], "content writing": ["blog writing", "blogging", "article writing"],
    "hubspot": [], "marketo": [], "growth marketing": ["growth hacking", "user acquisition"],
    "brand management": ["brand strategy"], "market research": ["competitive analysis", "competitor analysis"],
    "public relations": ["=PR", "media relations"], "influencer marketing": [], "conversion rate optimization": ["cro"],
    "campaign management": ["marketing campaigns", "campaign management"], "product marketing": ["product positioning", "product messaging"],
    "editing": ["proofreading", "copyediting"], "technical writing": ["technical documentation", "api documentation", "docs-as-code"],
    "journalism": ["reporter", "news writing"], "cms": ["wordpress", "contentful", "webflow"],
    # sales / customer
    "sales": ["selling"], "b2b sales": ["b2b"], "saas sales": [], "lead generation": ["prospecting", "lead gen"],
    "cold calling": ["cold outreach", "outbound"], "crm": ["salesforce", "zoho crm", "pipedrive"],
    "account management": ["key accounts", "client relationships"], "negotiation": [], "business development": ["=BD"],
    "customer success": ["customer retention", "churn reduction", "onboarding customers"],
    "customer support": ["customer service", "help desk", "helpdesk", "technical support"],
    "zendesk": ["freshdesk", "intercom"], "quota attainment": ["quota"],
    # finance / accounting
    "accounting": ["bookkeeping", "general ledger"], "financial analysis": ["financial modeling", "financial modelling", "dcf"],
    "fp&a": ["financial planning and analysis", "financial planning"], "gaap": ["ifrs", "ind as"],
    "auditing": ["internal audit", "external audit", "statutory audit", "auditor"], "taxation": ["tax returns", "tax compliance", "gst", "income tax", "tax filing"], "tally": ["tally erp"],
    "quickbooks": ["xero"], "sap": ["sap fico", "sap erp"], "accounts payable": ["accounts receivable", "ap/ar"],
    "reconciliation": ["bank reconciliation"], "valuation": [], "investment banking": [], "equity research": [],
    "cfa": [], "cpa": ["chartered accountant", "ca inter"], "payroll": [], "compliance": ["regulatory compliance", "kyc", "aml"],
    # hr / people
    "recruiting": ["recruitment", "talent acquisition", "sourcing candidates", "full-cycle recruiting", "full cycle recruiting"], "onboarding": [],
    "employee relations": [], "hris": ["workday", "bamboohr"], "compensation": ["compensation and benefits", "benefits administration"],
    "performance management": [], "learning and development": ["l&d", "training and development"],
    "hr policies": ["labor law", "employment law"],
    # operations / supply chain
    "operations management": ["operations management", "operational excellence"], "supply chain": ["supply chain management"], "logistics": [],
    "procurement": ["purchasing", "vendor management", "strategic sourcing"], "inventory management": ["inventory"],
    "erp": ["oracle erp", "netsuite"], "data entry": [],
    # healthcare
    "patient care": ["patient assessment"], "nursing": ["registered nurse", "=RN", "nurse"], "emr": ["ehr", "=Epic", "cerner", "electronic health records"],
    "clinical research": ["clinical trials", "gcp guidelines"], "bls": ["acls", "cpr"], "medication administration": [],
    "phlebotomy": [], "pharmacology": [], "medical coding": ["icd-10", "cpt coding"], "hipaa": [],
    "triage": [], "public health": ["epidemiology"],
    # education
    "teaching": ["classroom management", "taught"], "curriculum development": ["lesson planning", "curriculum design"],
    "instructional design": ["e-learning", "elearning", "articulate storyline"], "tutoring": [],
    # legal
    "contract drafting": ["contract review", "contract negotiation", "drafting agreements"], "legal research": [], "litigation": [], "corporate law": [],
    "intellectual property": ["ip law", "patents"],
    # soft-ish but searchable
    "communication": ["communication skills"], "leadership": ["team leadership"],
    "mentoring": ["mentorship"], "public speaking": ["presentations"],
}

# Skills too generic to drive matching on their own (still shown as matched)
WEAK_SKILLS = {"communication", "leadership", "mentoring", "public speaking", "excel", "git", "agile",
               "jira", "ai", "data entry", "c", "r", "go", "editing", "public relations", "sales",
               "onboarding", "budgeting", "compliance", "stakeholder management", "linux", "oop",
               "data structures", "algorithms", "html", "css", "sql", "rest api", "networking"}

# Title phrases that say little about the specific role. When a job title matches
# both a generic and a specific phrase (e.g. "Frontend Software Engineer"), the
# specific one decides the role family.
GENERIC_TITLE_PHRASES = {"software engineer", "software developer", "sde", "software development engineer",
                         "programmer", "application developer", "member of technical staff", "web developer",
                         "product engineer", "platform engineer", "systems engineer", "testing", "writer",
                         "analytics", "finance", "accounting", "legal", "compliance", "operations", "sales",
                         "security", "clinical", "healthcare", "patient", "mobile", "communications",
                         "investment", "planner", "buyer", "inventory", "editor", "trainer", "curriculum",
                         "java engineer", "python engineer", "research scientist", "research engineer",
                         "marketing", "software engineering"}

# --------------------------------------------------------------------- roles
# Each role family has:
#   titles      phrases that identify the role in a job title (lowercase)
#   skills      canonical skills that indicate a candidate fits this role
#   group       broader function; jobs in the same group get partial credit
#   queries     search phrases for keyword-search sources (JSearch, Adzuna, Himalayas)
#   remotive    Remotive category slug(s)
#   jobicy      Jobicy industry slug(s)
#   internshala Internshala category slug(s) (India)
ROLES = {
    "backend": dict(
        name="Backend Engineer", group="engineering",
        titles=["backend", "back-end", "back end", "server-side", "api engineer", "java developer",
                "python developer", "golang developer", "go developer", "go engineer", "node developer", "node.js developer",
                "php developer", ".net developer", "ruby developer", "platform engineer", "software engineer",
                "software developer", "sde", "software development engineer", "programmer", "application developer",
                "member of technical staff", "java engineer", "python engineer", "software engineering",
                "engineering manager"],
        skills=["java", "spring boot", "spring", "python", "go", "node.js", "express", "django", "flask", "fastapi",
                "rest api", "microservices", "postgresql", "mysql", "redis", "kafka", "distributed systems",
                "system design", "jdbc", "servlets", "hibernate", ".net", "c#", "rails", "grpc", "mongodb",
                "nestjs", "laravel", "rabbitmq", "oauth"],
        queries=["backend developer", "software engineer"], remotive=["software-development"], jobicy=["dev"],
        internshala=["backend-development", "software-development", "java"]),
    "frontend": dict(
        name="Frontend Engineer", group="engineering",
        titles=["frontend", "front-end", "front end", "ui engineer", "ui developer", "react developer",
                "angular developer", "vue developer", "javascript developer", "web developer", "web engineer"],
        skills=["javascript", "typescript", "react", "next.js", "vue", "angular", "svelte", "html", "css", "redux",
                "tailwind", "webpack", "web accessibility", "responsive design", "jquery", "figma"],
        queries=["frontend developer", "react developer"], remotive=["software-development"], jobicy=["dev"],
        internshala=["front-end-development", "web-development", "reactjs-development"]),
    "fullstack": dict(
        name="Full-Stack Engineer", group="engineering",
        titles=["full stack", "full-stack", "fullstack", "mern", "mean stack", "software engineer",
                "software developer", "web developer", "sde", "product engineer"],
        skills=["javascript", "typescript", "react", "node.js", "express", "next.js", "python", "django",
                "rest api", "mongodb", "postgresql", "html", "css", "graphql", "rails", "java", "spring boot"],
        queries=["full stack developer", "software engineer"], remotive=["software-development"], jobicy=["dev"],
        internshala=["full-stack-development", "web-development", "software-development"]),
    "mobile": dict(
        name="Mobile Developer", group="engineering",
        titles=["android", "ios", "mobile", "flutter", "react native", "app developer"],
        skills=["android", "ios", "kotlin", "swift", "flutter", "dart", "react native", "objective-c", "jetpack compose"],
        queries=["mobile app developer", "android developer", "ios developer"], remotive=["software-development"],
        jobicy=["dev"], internshala=["android-app-development", "mobile-app-development", "flutter-development"]),
    "devops": dict(
        name="DevOps / Cloud Engineer", group="engineering",
        titles=["devops", "dev ops", "site reliability", "sre", "cloud engineer", "infrastructure engineer",
                "platform engineer", "systems engineer", "build engineer", "release engineer", "linux administrator",
                "system administrator", "sysadmin", "cloud architect"],
        skills=["aws", "gcp", "azure", "docker", "kubernetes", "terraform", "ansible", "helm", "jenkins", "ci/cd",
                "linux", "bash", "prometheus", "observability", "sre", "networking", "serverless"],
        queries=["devops engineer", "cloud engineer", "site reliability engineer"], remotive=["devops"],
        jobicy=["admin"], internshala=["cloud-computing", "devops"]),
    "qa": dict(
        name="QA / Test Engineer", group="engineering",
        titles=["qa", "quality assurance", "test engineer", "tester", "sdet", "software development engineer in test",
                "automation engineer", "test automation", "testing"],
        skills=["playwright", "selenium", "cypress", "jest", "pytest", "junit", "test automation", "manual testing",
                "api testing", "performance testing", "qa", "tdd"],
        queries=["qa automation engineer", "sdet", "software tester"], remotive=["qa"], jobicy=["qa-testing"],
        internshala=["software-testing"]),
    "security": dict(
        name="Security Engineer", group="engineering",
        titles=["security", "cybersecurity", "cyber security", "soc analyst", "penetration tester", "pentester",
                "appsec", "infosec", "threat", "vulnerability"],
        skills=["cybersecurity", "penetration testing", "siem", "soc", "iam", "cryptography", "owasp",
                "vulnerability management", "incident response", "network security", "threat modeling"],
        queries=["security engineer", "cybersecurity analyst"], remotive=["software-development"],
        jobicy=["cybersecurity"], internshala=["cyber-security", "ethical-hacking"]),
    "ml_engineer": dict(
        name="ML / AI Engineer", group="data",
        titles=["machine learning", "ml engineer", "ai engineer", "deep learning", "nlp engineer", "computer vision",
                "applied scientist", "research engineer", "llm", "generative ai", "mlops", "ai/ml", "ai researcher",
                "research scientist"],
        skills=["machine learning", "deep learning", "nlp", "computer vision", "llm", "rag", "pytorch",
                "tensorflow", "scikit-learn", "hugging face", "mlops", "python", "xai"],
        queries=["machine learning engineer", "ai engineer"], remotive=["artificial-intelligence", "data"],
        jobicy=["data-science"], internshala=["machine-learning", "artificial-intelligence-ai"]),
    "data_scientist": dict(
        name="Data Scientist", group="data",
        titles=["data scientist", "data science", "quantitative", "statistician", "decision scientist",
                "research scientist"],
        skills=["machine learning", "statistics", "python", "r", "sql", "pandas", "numpy", "scikit-learn",
                "a/b testing", "time series", "data visualization", "deep learning", "nlp", "jupyter"],
        queries=["data scientist"], remotive=["data"], jobicy=["data-science"],
        internshala=["data-science", "machine-learning"]),
    "data_analyst": dict(
        name="Data / Business Analyst", group="data",
        titles=["data analyst", "business analyst", "analytics", "bi analyst", "business intelligence",
                "reporting analyst", "insights analyst", "product analyst", "marketing analyst", "operations analyst"],
        skills=["sql", "excel", "tableau", "power bi", "looker", "data analysis", "data visualization", "python",
                "statistics", "google analytics", "business analysis", "a/b testing", "r"],
        queries=["data analyst", "business analyst"], remotive=["data"], jobicy=["data-science"],
        internshala=["data-analytics", "business-analytics"]),
    "data_engineer": dict(
        name="Data Engineer", group="data",
        titles=["data engineer", "analytics engineer", "etl developer", "big data", "data platform"],
        skills=["spark", "airflow", "dbt", "etl", "data warehousing", "snowflake", "bigquery", "redshift",
                "databricks", "kafka", "sql", "python", "hadoop", "scala"],
        queries=["data engineer"], remotive=["data"], jobicy=["data-science"], internshala=["data-science"]),
    "embedded": dict(
        name="Embedded / Hardware Engineer", group="engineering",
        titles=["embedded", "firmware", "hardware engineer", "fpga", "vlsi", "electronics engineer",
                "iot", "robotics", "asic", "pcb"],
        skills=["embedded systems", "rtos", "microcontrollers", "c", "c++", "verilog", "vhdl", "fpga",
                "pcb design", "iot", "robotics", "assembly"],
        queries=["embedded software engineer", "firmware engineer"], remotive=["engineering"], jobicy=["engineering"],
        internshala=["embedded-systems", "electronics", "internet-of-things-iot"]),
    "blockchain": dict(
        name="Blockchain / Web3 Developer", group="engineering",
        titles=["blockchain", "web3", "smart contract", "solidity", "defi", "crypto"],
        skills=["blockchain", "web3", "ethereum", "smart contracts", "solidity"],
        queries=["blockchain developer"], remotive=["software-development"], jobicy=["dev"],
        internshala=["blockchain-development"]),
    "mechanical": dict(
        name="Mechanical / Manufacturing Engineer", group="engineering_core",
        titles=["mechanical engineer", "design engineer", "manufacturing engineer", "production engineer",
                "process engineer", "quality engineer", "maintenance engineer", "automotive engineer"],
        skills=["autocad", "solidworks", "cad", "ansys", "six sigma", "quality control", "plc", "matlab"],
        queries=["mechanical engineer", "manufacturing engineer"], remotive=["engineering"], jobicy=["engineering"],
        internshala=["mechanical", "automobile-engineering"]),
    "product_manager": dict(
        name="Product Manager", group="product",
        titles=["product manager", "product owner", "product lead", "associate product manager", "apm",
                "technical product manager", "group product manager", "head of product", "director of product",
                "vp of product", "product management"],
        skills=["product management", "roadmapping", "agile", "requirements gathering", "okrs", "go-to-market",
                "stakeholder management", "a/b testing", "user research", "jira", "market research", "sql"],
        queries=["product manager"], remotive=["product"], jobicy=["management"],
        internshala=["product-management"]),
    "project_manager": dict(
        name="Project / Program Manager", group="product",
        titles=["project manager", "program manager", "project coordinator", "delivery manager", "scrum master",
                "pmo", "programme manager", "technical program manager"],
        skills=["project management", "agile", "stakeholder management", "risk management", "budgeting", "jira",
                "process improvement"],
        queries=["project manager", "program manager"], remotive=["project-management"],
        jobicy=["project-management"], internshala=["project-management", "operations"]),
    "product_designer": dict(
        name="Product / UX Designer", group="design",
        titles=["product designer", "ux designer", "ui designer", "ui/ux", "ux/ui", "interaction designer",
                "user experience", "ux researcher", "design lead", "visual designer", "web designer", "service designer"],
        skills=["figma", "sketch", "adobe xd", "ui design", "ux design", "user research", "wireframing",
                "prototyping", "design systems", "interaction design", "information architecture", "web accessibility"],
        queries=["product designer", "ux designer"], remotive=["design"], jobicy=["design-multimedia"],
        internshala=["ui-ux-design"]),
    "graphic_designer": dict(
        name="Graphic / Visual Designer", group="design",
        titles=["graphic designer", "visual designer", "brand designer", "illustrator", "motion designer",
                "video editor", "creative designer", "art director", "3d artist", "animator"],
        skills=["photoshop", "illustrator", "indesign", "after effects", "premiere pro", "branding", "typography",
                "motion design", "3d modeling", "illustration", "canva", "figma"],
        queries=["graphic designer"], remotive=["design"], jobicy=["design-multimedia"],
        internshala=["graphic-design", "video-making-editing", "animation"]),
    "marketing": dict(
        name="Marketing", group="marketing",
        titles=["marketing", "product marketing", "marketing manager", "marketing specialist", "growth marketing", "growth marketer", "growth manager", "seo", "sem", "ppc", "performance marketer",
                "demand generation", "brand manager", "social media", "community manager", "campaign manager",
                "user acquisition", "crm manager", "lifecycle marketing", "ecommerce manager"],
        skills=["digital marketing", "seo", "sem", "google ads", "meta ads", "google analytics",
                "social media marketing", "content marketing", "email marketing", "hubspot", "marketo",
                "growth marketing", "brand management", "market research", "conversion rate optimization",
                "campaign management", "product marketing", "influencer marketing"],
        queries=["digital marketing", "marketing manager"], remotive=["marketing"], jobicy=["marketing"],
        internshala=["digital-marketing", "marketing", "social-media-marketing"]),
    "content": dict(
        name="Content / Writing", group="marketing",
        titles=["content writer", "copywriter", "content strategist", "editor", "technical writer",
                "content marketing", "writer", "journalist", "communications", "content manager"],
        skills=["copywriting", "content writing", "content marketing", "editing", "technical writing", "seo",
                "journalism", "cms", "public relations"],
        queries=["content writer", "copywriter"], remotive=["writing"], jobicy=["copywriting"],
        internshala=["content-writing", "journalism"]),
    "sales": dict(
        name="Sales / Business Development", group="sales",
        titles=["sales", "account executive", "business development", "sdr", "bdr", "bde", "inside sales",
                "partnerships", "relationship manager", "territory manager", "sales representative"],
        skills=["sales", "b2b sales", "saas sales", "lead generation", "cold calling", "crm", "negotiation",
                "business development", "quota attainment", "account management"],
        queries=["account executive", "business development"], remotive=["sales", "business-development"],
        jobicy=["business"], internshala=["business-development-sales", "sales"]),
    "customer_success": dict(
        name="Customer Success / Support", group="support",
        titles=["customer success", "customer support", "customer service", "support specialist", "support engineer",
                "account manager", "client success", "technical support", "help desk", "customer experience"],
        skills=["customer success", "customer support", "zendesk", "crm", "account management", "communication"],
        queries=["customer success manager", "customer support"], remotive=["customer-service", "account-management"],
        jobicy=["supporting"], internshala=["customer-service"]),
    "finance": dict(
        name="Finance / Accounting", group="finance",
        titles=["accountant", "accounting", "financial analyst", "finance", "fp&a", "controller", "auditor",
                "bookkeeper", "tax", "treasury", "investment", "equity research", "credit analyst", "payroll"],
        skills=["accounting", "financial analysis", "fp&a", "gaap", "auditing", "taxation", "tally", "quickbooks",
                "sap", "accounts payable", "reconciliation", "valuation", "excel", "cfa", "cpa", "payroll"],
        queries=["financial analyst", "accountant"], remotive=["finance"], jobicy=["accounting-finance"],
        internshala=["finance", "accounts"]),
    "hr": dict(
        name="HR / Recruiting", group="people",
        titles=["recruiter", "talent acquisition", "hr", "human resources", "people operations", "people partner",
                "hrbp", "talent partner", "sourcer", "people ops"],
        skills=["recruiting", "onboarding", "employee relations", "hris", "compensation", "performance management",
                "learning and development", "hr policies"],
        queries=["recruiter", "hr generalist"], remotive=["human-resources"], jobicy=["hr"],
        internshala=["human-resources-hr"]),
    "operations": dict(
        name="Operations / Supply Chain", group="operations",
        titles=["operations", "supply chain", "logistics", "procurement", "buyer", "planner", "inventory",
                "fulfillment", "warehouse"],
        skills=["operations management", "supply chain", "logistics", "procurement", "inventory management", "erp",
                "process improvement", "excel", "six sigma"],
        queries=["operations manager", "supply chain analyst"], remotive=["operations", "supply-chain"],
        jobicy=["management"], internshala=["operations", "supply-chain-management"]),
    "healthcare": dict(
        name="Nursing / Clinical", group="healthcare",
        titles=["nurse", "rn", "clinical", "medical assistant", "patient", "healthcare", "physician", "pharmacist",
                "therapist", "caregiver", "phlebotomist", "medical coder"],
        skills=["patient care", "nursing", "emr", "clinical research", "bls", "medication administration",
                "phlebotomy", "pharmacology", "medical coding", "hipaa", "triage", "public health"],
        queries=["registered nurse", "clinical research"], remotive=["medical"], jobicy=["healthcare"],
        internshala=["medicine", "pharmaceutical"]),
    "education": dict(
        name="Teaching / Education", group="education",
        titles=["teacher", "tutor", "instructor", "lecturer", "professor", "educator", "teaching assistant",
                "curriculum", "instructional designer", "trainer"],
        skills=["teaching", "curriculum development", "instructional design", "tutoring", "public speaking"],
        queries=["teacher", "instructional designer"], remotive=["education"], jobicy=["education"],
        internshala=["teaching", "education"]),
    "legal": dict(
        name="Legal / Compliance", group="legal",
        titles=["legal", "lawyer", "attorney", "counsel", "paralegal", "compliance", "solicitor", "associate attorney"],
        skills=["contract drafting", "legal research", "litigation", "corporate law", "intellectual property", "compliance"],
        queries=["legal counsel", "compliance analyst"], remotive=["legal", "compliance"], jobicy=["legal"],
        internshala=["law-legal"]),
}

# --------------------------------------------------------------------- seniority
LEVELS = ["intern", "entry", "mid", "senior", "lead", "executive"]
LEVEL_WORDS = {
    # checked in this order: first match wins
    "intern": ["intern", "internship", "trainee", "apprentice", "apprenticeship", "co-op", "working student",
               "werkstudent", "praktikum", "summer analyst", "placement year", "industrial placement"],
    "executive": ["director", "head of", "vp", "vice president", "chief", "cto", "cfo", "cmo", "coo", "ceo",
                  "svp", "evp", "managing partner"],
    "lead": ["lead", "staff engineer", "staff software", "staff data", "staff product", "staff machine",
             "staff ml", "staff designer", "staff research", "staff site", "principal", "architect", "distinguished", "senior manager", "manager ii",
             "engineering manager", "group product manager"],
    "senior": ["senior", "sr", "sr.", "iii", "experienced"],
    "entry": ["junior", "jr", "jr.", "entry level", "entry-level", "graduate", "new grad", "fresher", "freshers",
              "early career", "associate", "sde 1", "sde-1", "sde i", "engineer i", "engineer 1", "developer i",
              "analyst i", "university grad", "campus", "trainee"],
}
ENTRY_DESC_PHRASES = ["entry level", "entry-level", "new grad", "recent graduate", "fresher", "freshers",
                      "0-1 years", "0-2 years", "0 - 2 years", "0 to 2 years", "1-2 years", "no experience required",
                      "early career", "graduate program", "graduate scheme"]
CONVERSION_PHRASES = ["ppo", "pre-placement", "pre placement", "full-time conversion", "full time conversion",
                      "convert to full-time", "conversion to full-time", "full-time offer", "return offer",
                      "opportunity to convert", "possibility of conversion", "potential for full-time"]

# --------------------------------------------------------------------- places
# ISO2 -> names/aliases (lowercase), notable cities, remote-region words, Adzuna support, phone code
COUNTRIES = {
    "in": dict(name="India", aliases=["india", "bharat"], phone="+91", adzuna=True, region=["asia", "apac"],
               cities=["bangalore", "bengaluru", "pune", "mumbai", "hyderabad", "chennai", "delhi", "new delhi",
                       "gurgaon", "gurugram", "noida", "kolkata", "ahmedabad", "kochi", "jaipur", "indore",
                       "chandigarh", "coimbatore", "thiruvananthapuram", "trivandrum", "nagpur", "sangli", "kolhapur",
                       "nashik", "aurangabad", "lucknow", "bhubaneswar", "vadodara", "surat", "mysore", "mysuru",
                       "visakhapatnam", "goa", "mangalore", "navi mumbai", "thane", "bhopal", "patna", "ranchi"]),
    "us": dict(name="United States", aliases=["united states", "usa", "u.s.", "us", "united states of america"],
               phone="+1", adzuna=True, region=["americas", "north america"],
               cities=["new york", "nyc", "san francisco", "sf", "bay area", "seattle", "austin", "boston", "chicago",
                       "los angeles", "denver", "atlanta", "dallas", "houston", "miami", "washington", "san jose",
                       "mountain view", "palo alto", "menlo park", "sunnyvale", "san diego", "portland", "philadelphia",
                       "phoenix", "minneapolis", "pittsburgh", "raleigh", "salt lake city", "nashville", "detroit",
                       "columbus", "charlotte", "baltimore", "brooklyn", "cambridge, ma", "redmond", "irvine", "oakland"]),
    "gb": dict(name="United Kingdom", aliases=["united kingdom", "uk", "u.k.", "england", "scotland", "wales",
                                                "great britain", "britain"],
               phone="+44", adzuna=True, region=["europe", "emea"],
               cities=["london", "manchester", "edinburgh", "birmingham", "bristol", "leeds", "glasgow", "cambridge",
                       "oxford", "belfast", "liverpool", "sheffield", "nottingham", "reading", "brighton", "newcastle"]),
    "ca": dict(name="Canada", aliases=["canada"], phone="+1", adzuna=True, region=["americas", "north america"],
               cities=["toronto", "vancouver", "montreal", "ottawa", "calgary", "edmonton", "waterloo", "winnipeg",
                       "quebec city", "halifax", "victoria", "mississauga", "kitchener"]),
    "de": dict(name="Germany", aliases=["germany", "deutschland"], phone="+49", adzuna=True, region=["europe", "emea", "eu"],
               cities=["berlin", "munich", "münchen", "hamburg", "frankfurt", "cologne", "köln", "stuttgart",
                       "düsseldorf", "dusseldorf", "leipzig", "dresden", "nuremberg", "nürnberg", "hannover", "bremen",
                       "karlsruhe", "heidelberg", "bonn", "essen", "dortmund", "mannheim", "magdeburg"]),
    "fr": dict(name="France", aliases=["france"], phone="+33", adzuna=True, region=["europe", "emea", "eu"],
               cities=["paris", "lyon", "marseille", "toulouse", "nice", "nantes", "bordeaux", "lille"]),
    "nl": dict(name="Netherlands", aliases=["netherlands", "the netherlands", "holland"], phone="+31", adzuna=True,
               region=["europe", "emea", "eu"], cities=["amsterdam", "rotterdam", "the hague", "utrecht", "eindhoven"]),
    "ie": dict(name="Ireland", aliases=["ireland"], phone="+353", adzuna=False, region=["europe", "emea", "eu"],
               cities=["dublin", "cork", "galway", "limerick"]),
    "es": dict(name="Spain", aliases=["spain", "españa"], phone="+34", adzuna=True, region=["europe", "emea", "eu"],
               cities=["madrid", "barcelona", "valencia", "seville", "malaga"]),
    "it": dict(name="Italy", aliases=["italy", "italia"], phone="+39", adzuna=True, region=["europe", "emea", "eu"],
               cities=["milan", "rome", "turin", "bologna", "florence", "naples"]),
    "pl": dict(name="Poland", aliases=["poland", "polska"], phone="+48", adzuna=True, region=["europe", "emea", "eu"],
               cities=["warsaw", "krakow", "kraków", "wroclaw", "wrocław", "gdansk", "poznan"]),
    "ch": dict(name="Switzerland", aliases=["switzerland"], phone="+41", adzuna=True, region=["europe", "emea"],
               cities=["zurich", "zürich", "geneva", "basel", "lausanne", "bern"]),
    "se": dict(name="Sweden", aliases=["sweden"], phone="+46", adzuna=False, region=["europe", "emea", "eu"],
               cities=["stockholm", "gothenburg", "malmö", "malmo"]),
    "pt": dict(name="Portugal", aliases=["portugal"], phone="+351", adzuna=False, region=["europe", "emea", "eu"],
               cities=["lisbon", "porto"]),
    "au": dict(name="Australia", aliases=["australia"], phone="+61", adzuna=True, region=["apac", "oceania"],
               cities=["sydney", "melbourne", "brisbane", "perth", "adelaide", "canberra"]),
    "nz": dict(name="New Zealand", aliases=["new zealand"], phone="+64", adzuna=True, region=["apac", "oceania"],
               cities=["auckland", "wellington", "christchurch"]),
    "sg": dict(name="Singapore", aliases=["singapore"], phone="+65", adzuna=True, region=["asia", "apac"],
               cities=["singapore"]),
    "ae": dict(name="United Arab Emirates", aliases=["united arab emirates", "uae"], phone="+971", adzuna=False,
               region=["emea", "middle east", "mena"], cities=["dubai", "abu dhabi", "sharjah"]),
    "za": dict(name="South Africa", aliases=["south africa"], phone="+27", adzuna=True, region=["emea", "africa"],
               cities=["cape town", "johannesburg", "durban", "pretoria"]),
    "br": dict(name="Brazil", aliases=["brazil", "brasil"], phone="+55", adzuna=True, region=["latam", "americas"],
               cities=["são paulo", "sao paulo", "rio de janeiro", "belo horizonte", "curitiba"]),
    "mx": dict(name="Mexico", aliases=["mexico", "méxico"], phone="+52", adzuna=True, region=["latam", "americas"],
               cities=["mexico city", "guadalajara", "monterrey"]),
    "ph": dict(name="Philippines", aliases=["philippines"], phone="+63", adzuna=False, region=["asia", "apac"],
               cities=["manila", "cebu", "makati", "quezon city"]),
    "pk": dict(name="Pakistan", aliases=["pakistan"], phone="+92", adzuna=False, region=["asia", "apac"],
               cities=["karachi", "lahore", "islamabad"]),
    "ng": dict(name="Nigeria", aliases=["nigeria"], phone="+234", adzuna=False, region=["emea", "africa"],
               cities=["lagos", "abuja"]),
    "jp": dict(name="Japan", aliases=["japan"], phone="+81", adzuna=False, region=["asia", "apac"],
               cities=["tokyo", "osaka", "kyoto", "yokohama"]),
}

US_STATES = ["AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA", "HI", "ID", "IL", "IN", "IA", "KS", "KY",
             "LA", "ME", "MD", "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ", "NM", "NY", "NC", "ND",
             "OH", "OK", "OR", "PA", "RI", "SC", "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY", "DC"]
CA_PROVINCES = ["ON", "BC", "QC", "AB", "MB", "NS", "SK", "NB", "NL", "PE"]

CITY_ALIASES = {  # spelling variants that should count as the same place
    "bangalore": ["bengaluru"], "bengaluru": ["bangalore"], "gurgaon": ["gurugram"], "gurugram": ["gurgaon"],
    "new york": ["nyc", "new york city", "brooklyn", "manhattan"], "san francisco": ["sf", "bay area"],
    "munich": ["münchen"], "cologne": ["köln"], "zurich": ["zürich"], "mumbai": ["navi mumbai", "thane"],
    "delhi": ["new delhi", "ncr", "noida", "gurgaon", "gurugram"], "new delhi": ["delhi", "ncr"],
    "trivandrum": ["thiruvananthapuram"], "thiruvananthapuram": ["trivandrum"], "mysore": ["mysuru"],
    "krakow": ["kraków"], "wroclaw": ["wrocław"], "dusseldorf": ["düsseldorf"], "sao paulo": ["são paulo"],
}

REMOTE_WORDS = ["remote", "anywhere", "worldwide", "global", "work from home", "wfh", "distributed",
                "fully remote", "100% remote", "remote-first", "home based", "home-based"]
