import sys
import warnings

from datetime import datetime

from family.crew import Family
warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

def run():
    """
    Run the crew.
    """
    
    inputs = {
        "project_requirements": """
            Build a simple marketplace web application.

            Core features:
            - Users can register and log in (email + password)
            - Sellers can create product listings with title, description, price, and image URL
            - Buyers can browse all listings and search by title or category
            - Buyers can add products to a cart and place orders
            - Sellers can view and manage their own listings (create, edit, delete)
            - Each user has a profile page showing their listings or order history

            Technical constraints:
            - Backend: FastAPI + SQLite (via SQLAlchemy)
            - Frontend: React (no TypeScript, plain JSX)
            - Auth: JWT tokens stored in localStorage
            - No payment processing — orders are placed but not charged
            - No file upload — image is provided as a URL string
            - REST API only, no GraphQL
            - Single-page application, React Router for navigation

            Pages:
            - / — homepage with featured listings
            - /login and /register — auth pages
            - /listings — browse all products with search bar
            - /listings/:id — single product page
            - /cart — shopping cart
            - /dashboard — seller dashboard to manage own listings
            - /profile/:id — public user profile

            Out of scope:
            - Email verification
            - Reviews and ratings
            - Real-time features (chat, notifications)
            - Admin panel
        """
    }

    try:
        Family().crew().kickoff(inputs=inputs)
    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")


def train():
    """
    Train the crew for a given number of iterations.
    """
    inputs = {
        "topic": "AI LLMs",
        'current_year': str(datetime.now().year)
    }
    try:
        Family().crew().train(n_iterations=int(sys.argv[1]), filename=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")

def replay():
    """
    Replay the crew execution from a specific task.
    """
    try:
        Family().crew().replay(task_id=sys.argv[1])

    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")

def test():
    """
    Test the crew execution and returns the results.
    """
    inputs = {
        "topic": "AI LLMs",
        "current_year": str(datetime.now().year)
    }

    try:
        Family().crew().test(n_iterations=int(sys.argv[1]), eval_llm=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while testing the crew: {e}")

def run_with_trigger():
    """
    Run the crew with trigger payload.
    """
    import json

    if len(sys.argv) < 2:
        raise Exception("No trigger payload provided. Please provide JSON payload as argument.")

    try:
        trigger_payload = json.loads(sys.argv[1])
    except json.JSONDecodeError:
        raise Exception("Invalid JSON payload provided as argument")

    inputs = {
        "crewai_trigger_payload": trigger_payload,
        "topic": "",
        "current_year": ""
    }

    try:
        result = Family().crew().kickoff(inputs=inputs)
        return result
    except Exception as e:
        raise Exception(f"An error occurred while running the crew with trigger: {e}")
