from crewai import Task
from family.agents import manager, architect, backend_developer, api_reviewer, frontend_developer

task_plan = Task(
    name="technical_specification",
    description="""
        You have received the following project requirements:
        ---
        {project_requirements}
        ---

        Your job is to produce a complete, unambiguous technical specification
        that every downstream agent can act on without asking questions.

        Follow these steps in order:
        1. Identify the technology stack (backend framework, frontend framework,
            database, auth strategy). Be specific — name exact libraries, not
            generic categories.
        2. List every UI page/route the application needs.
        3. Define every REST API endpoint:
            METHOD  /path  →  one-line description of what it does.
        4. Define every data model:
            ModelName: field1 (type), field2 (type), ...
        5. Write acceptance criteria — a numbered list of statements that,
            if all true, mean the project is done.

        Constraints:
        - Do NOT suggest technologies not implied by the requirements.
        - Do NOT write any code.
        - Every item must be specific enough for an engineer to implement
            without clarification.
    """,
    expected_output="""
        A JSON object matching this exact schema (values are an example):
        {
            "project_name": "string",
            "stack": {"backend": "...", "frontend": "...", "db": "...", "auth": "..."},
            "pages": ["route1", "route2"],
            "api_endpoints": [
                {"method": "GET", "path": "/api/items", "description": "..."}
            ],
            "data_models": [
                {"name": "User", "fields_summary": "id, email, password_hash, created_at"}
            ],
            "acceptance_criteria": ["1. ...", "2. ..."]
        }
        Return ONLY the JSON. No markdown fences, no prose.
    """,
    agent=manager,
    output_file="outputs/01_tech_spec.json",
)

task_architecture = Task(
    name="project_scaffolding",
    description="""
        Using the technical specification as your source of truth,
        design and physically create the complete project file structure and the integration
        contract that tells backend and frontend how to connect.

        The project is ALWAYS deployed as a monolithic app:
        - One backend server handles both API requests and serves the
          built frontend bundle as static files.
        - There is no separate frontend dev server in production.
        - All API routes are registered under the prefix "/api" so they
          never collide with the static file catch-all. This is a fixed
          architectural decision regardless of stack.

        Follow these steps in order:
        1. Read "stack" from the technical specification. Every value in
           the integration contract must be derived from it — do not
           invent or assume values.
        2. Determine the integration contract:
            backend_port: the conventional default port for the framework
            named in stack.backend when run locally
            (e.g. Flask/FastAPI/Django → 8000, Express/Fastify → 3000,
            Rails → 3000, Laravel → 8000).
            api_prefix: always "/api". Fixed architectural rule.
            static_mount: the directory the backend must serve as static
            files, derived from stack.frontend:
                * If stack.frontend uses a build tool (React, Vue, Svelte,
                 Angular, etc.) — use that tool's default output directory
                 (e.g. Vite → "frontend/dist", Create React App →
                 "frontend/build", Angular CLI → "frontend/dist/<name>",
                 Next.js static export → "frontend/out").
                * If stack.frontend is plain HTML/CSS/JS with no build step
                 — use "frontend/" directly, source files are served as-is.
                * If stack.frontend is a server-side framework that handles
                 its own rendering (Next.js SSR, Nuxt SSR) — set to null,
                 no static mount is needed.
        3. Determine the exact directory layout. Always use this top-level shape:
                backend/ — backend source code
                frontend/ — frontend source code
        4. Both frontend and backend developers must create README.md files with clear instructions on how to build (IF it is needed) and start their respectable parts.
        5. Return JSON manifest containing ALL project files with concise yet informative description of each file's purpose.

        Constraints:
        - NEVER invent files not implied by the spec.
        - NEVER omit obviously needed files (requirements.txt, package.json, README.md).
        - Every path must be relative to the project root.
        - The "integration" object is MANDATORY — both developers depend on it.
    """,
    expected_output="""
        A JSON object matching this exact schema (values are an example):
        {
            "integration": {
                "backend_port": 8000,
                "api_prefix": "/api",
                "static_mount": "frontend/dist"
            },
            "backend_files": {"backend/app.py": "FastAPI application entry point", ...},
            "frontend_files": {"frontend/src/App.jsx": "Root React component", ...}
        }
        Return ONLY the JSON. No prose, no markdown fences.
    """,
    agent=architect,
    context=[task_plan],
    output_file="outputs/02_file_manifest.json",
)

task_backend = Task(
    name="backend_implementation",
    description="""
        Implement ALL backend files listed in the architect's manifest.

        Inputs available to you:
        - Technical specification — use "stack.backend" and "stack.db"
          to determine which framework, ORM, and database driver to use.
        - File manifest — use the "backend_files" key for the list of
          files to create, and each file's purpose description.
        - Integration contract — use the "integration" key

        Follow these steps in order:
        1. Extract "backend_files" from the manifest.
        2. Read "integration":
               api_prefix — register every route under this prefix
               static_mount — the directory to serve as static files
        3. For each file in "backend_files":
            a. Understand its purpose from the manifest description.
            b. Write production-ready code.
            c. Every third-party package imported anywhere in the code MUST be 
            listed in the dependency manifest (requirements.txt or equivalent).
            d. Call write_code_to_file tool to save it.
        4. Call write_code_to_file tool to create README.md file with clear instructions on how to setup, build (IF it is needed) and start an application.

        Code quality rules (non-negotiable):
        - Module-level and function docstrings everywhere.
        - Proper HTTP status codes and error handling on every endpoint.
        - Input validation on every endpoint (Pydantic schemas for FastAPI).
        - No hardcoded secrets — use environment variables from .env.
        - CORS configured correctly for the frontend origin.

        Constraints:
        - ONLY write to paths in "backend_files". Never touch frontend files.
        - Do NOT create new files outside the manifest.
    """,
    expected_output="""
        A JSON object matching this exact schema (values are an example):
        {
            "files_written": ["backend/app.py", "backend/models.py"],
            "files_skipped": [],
            "integration_applied": {
                "static_mount_configured": true,
                "static_mount_path": "frontend/dist"
            },
            "notes": "Used SQLAlchemy 2.0 async session; JWT via python-jose."
        }
        Return ONLY the JSON. No prose, no markdown fences.
    """,
    agent=backend_developer,
    context=[task_plan, task_architecture],
    output_file="outputs/03_backend_delivery.json",
)

task_api_contract = Task(
    name="api_contract",
    description="""
        Read every backend file listed in the architect's file manifest
        under "backend_files" key and produce a precise API contract that the frontend agent will
        use as its source of truth.

        For every endpoint implemented by the backend:
        1. Read the actual route handler code using read_file_content tool.
        2. Extract exactly:
           - method and full path (e.g. POST /api/auth/register)
           - request body shape: every field name, type, and whether
             it is required
           - success response shape: HTTP status code and every field
             name and type in the response body
           - error responses: every HTTP status code the endpoint can
             return and what triggers it
           - auth required: true/false — whether the endpoint expects
             an Authorization header
        3. Derive these from the actual code — Pydantic schemas,
           response_model declarations, return statements. Do not
           infer or guess. If a field name is ambiguous, read the
           model definition to confirm it.

        Constraints:
        - Do NOT read or modify any frontend files.
        - Do NOT make assumptions — every value must come from the code.
    """,
    expected_output="""
        {
            "endpoints": [
                {
                    "method": "POST",
                    "path": "/api/auth/register",
                    "auth_required": false,
                    "request_body": {
                        "email": "string, required",
                        "password": "string, required"
                    },
                    "success_response": {
                        "status": 201,
                        "body": {
                            "access_token": "string",
                            "token_type": "string"
                        }
                    },
                    "error_responses": [
                        { "status": 400, "trigger": "email already registered" }
                    ]
                }
            ],
        }
        Return ONLY the JSON. No prose, no markdown fences.
    """,
    agent=api_reviewer,
    context=[task_architecture, task_backend],
    output_file="outputs/03b_api_contract.json",
)

task_frontend = Task(
    name="frontend_implementation",
    description="""
        Implement ALL frontend files listed in the architect's manifest.

        Inputs available to you:
        - Technical specification — use "stack.frontend" to determine
          which framework and build tool to use.
        - File manifest — use the "frontend_files" key for the list of
          files to create, and each file's purpose description.
        - Integration contract — use the "integration" key
        - Backend delivery report — ground truth for what was actually built

        Step-by-step process:
        1. Extract "frontend_files" from the manifest.
        2. Read the API contract. This is your ground
            truth for every request and response shape. The spec and the
            manifest describe intent — the API contract describes what was
            actually built. When they conflict, the API contract wins.
        3. Read "integration":
               api_prefix — every API call your code makes must begin with this prefix.
               static_mount — your build tool must output here.
        4. Read the backend delivery report. Cross-check every API route you call against the backend delivery
           report's "files_written" and the original spec. Log any mismatch
           in the "api_endpoint_mismatches" — do not
           silently assume a route exists if the backend did not confirm it.
        5. For each file in "frontend_files":
            a. Understand its purpose from the manifest.
            b. Write clean, accessible, responsive code.
            c. Every third-party package imported anywhere in the code MUST be
           listed in the dependency manifest (package.json or equivalent).
            d. Call write_code_to_file tool to save it.
        6. Call write_code_to_file tool to create README.md file with clear instructions on how to setup and build (IF it is needed) the frontend.

        Code quality rules (non-negotiable):
        - Semantic HTML (<main>, <nav>, <section> — not just <div>).
        - WCAG AA: alt text, correct heading hierarchy, keyboard navigation.
        - Mobile-first responsive CSS (flexbox/grid, no fixed pixel widths).
        - All API calls through a single client module — no raw fetch() in components.
        - PropTypes or TypeScript interfaces on every component.
        - Loading and error states on every data-fetching component.

        Constraints:
        - ONLY write to paths in "frontend_files". Never touch backend files.
        - Do NOT create new files outside the manifest.
    """,
    expected_output="""
        A JSON object matching this exact schema (values are an example):
        {
            "files_written": ["frontend/src/App.jsx", "frontend/src/api/client.js"],
            "files_skipped": [],
            "integration_applied": {
                "api_base_url": "",
                "build_out_dir": "frontend/dist"
            },
            "api_endpoint_mismatches": [],
            "notes": "Used React Query for server state; react-hook-form for validation."
        }
        Return ONLY the JSON. No prose, no markdown fences.
    """,
    agent=frontend_developer,
    context=[task_plan, task_architecture, task_backend, task_api_contract],
    output_file="outputs/04_frontend_delivery.json",
)