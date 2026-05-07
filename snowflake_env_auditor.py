import os
import logging
import snowflake.connector
from dotenv import load_dotenv

# Set up logging for the script
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def load_environment_variables():
    """
    Loads environment variables from the .env file.
    Validates that all required Snowflake connection parameters are present.
    """
    # Load variables from .env file into the script's environment
    load_dotenv()
    
    # Define the necessary credentials for our connection
    required_vars = [
        "SNOWFLAKE_USER",
        "SNOWFLAKE_PASSWORD",
        "SNOWFLAKE_ACCOUNT",
        "SNOWFLAKE_WAREHOUSE",
        "SNOWFLAKE_DATABASE",
        "SNOWFLAKE_SCHEMA",
        "SNOWFLAKE_ROLE"
    ]
    
    env_vars = {}
    missing_vars = []
    
    # Check each required variable to ensure it was loaded properly
    for var in required_vars:
        value = os.getenv(var)
        if not value:
            missing_vars.append(var)
        env_vars[var] = value
        
    # Fail fast if anything is missing so we don't attempt an invalid connection
    if missing_vars:
        raise ValueError(f"Missing required environment variables in .env: {', '.join(missing_vars)}")
        
    return env_vars

def audit_snowflake_environment(env_vars):
    """
    Establishes a connection to Snowflake and executes an environment audit query.
    Uses try/except/finally blocks to ensure safe resource management.
    """
    conn = None
    logger.info("Attempting to connect to Snowflake...")
    
    try:
        # Step 1: Establish the connection using the loaded variables
        conn = snowflake.connector.connect(
            user=env_vars["SNOWFLAKE_USER"],
            password=env_vars["SNOWFLAKE_PASSWORD"],
            account=env_vars["SNOWFLAKE_ACCOUNT"],
            warehouse=env_vars["SNOWFLAKE_WAREHOUSE"],
            database=env_vars["SNOWFLAKE_DATABASE"],
            schema=env_vars["SNOWFLAKE_SCHEMA"],
            role=env_vars["SNOWFLAKE_ROLE"]
        )
        logger.info("Successfully connected to Snowflake!")
        
        # Step 2: Create a cursor to execute SQL commands
        cursor = conn.cursor()
        
        # Step 3: Define our audit query to verify the session context
        query = """
            SELECT 
                CURRENT_VERSION() AS SNOWFLAKE_VERSION, 
                CURRENT_ROLE() AS ACTIVE_ROLE, 
                CURRENT_WAREHOUSE() AS ACTIVE_WAREHOUSE, 
                CURRENT_DATABASE() AS ACTIVE_DATABASE;
        """
        
        logger.info("Executing environment audit query...")
        cursor.execute(query)
        
        # Step 4: Fetch and print the results
        result = cursor.fetchone()
        
        print("\n" + "="*45)
        print("❄️  SNOWFLAKE ENVIRONMENT AUDIT REPORT ❄️")
        print("="*45)
        print(f"Snowflake Version : {result[0]}")
        print(f"Active Role       : {result[1]}")
        print(f"Active Warehouse  : {result[2]}")
        print(f"Active Database   : {result[3]}")
        print("="*45 + "\n")
        
    except snowflake.connector.errors.DatabaseError as db_err:
        # Catch Snowflake-specific database or authentication errors
        logger.error(f"Database error occurred: {db_err}")
    except Exception as e:
        # Catch any other unexpected errors
        logger.error(f"An unexpected error occurred: {e}")
    finally:
        # Step 5: Clean up resources regardless of success or failure
        if 'cursor' in locals() and cursor:
            cursor.close()
        if conn:
            conn.close()
            logger.info("Snowflake connection closed safely.")

def main():
    """
    Main execution block to orchestrate the script.
    """
    logger.info("Starting Snowflake Environment Auditor...")
    try:
        env_vars = load_environment_variables()
        audit_snowflake_environment(env_vars)
    except ValueError as ve:
        logger.error(f"Configuration Error: {ve}")
        logger.info("Please ensure your .env file is correctly configured using .env.example as a template.")
    except Exception as e:
        logger.error(f"Script execution failed: {e}")
    finally:
        logger.info("Script execution finished.")

if __name__ == "__main__":
    main()
