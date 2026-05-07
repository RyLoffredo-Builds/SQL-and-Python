import os
import sys
import csv
import logging
from datetime import datetime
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
    load_dotenv()
    
    required_vars = [
        "SNOWFLAKE_USER",
        "SNOWFLAKE_PASSWORD",
        "SNOWFLAKE_ACCOUNT",
        "SNOWFLAKE_WAREHOUSE",
        "SNOWFLAKE_DATABASE",
        "SNOWFLAKE_SCHEMA"
    ]

    env_vars = {}
    missing_vars = []

    for var in required_vars:
        value = os.getenv(var)
        if not value:
            missing_vars.append(var)
        env_vars[var] = value

    if missing_vars:
        raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")

    # Optional — required for ACCOUNT_USAGE access if not the user's default role
    env_vars["SNOWFLAKE_ROLE"] = os.getenv("SNOWFLAKE_ROLE")

    return env_vars

def connect_to_snowflake(env_vars):
    """
    Establishes a connection to Snowflake using the provided environment variables.
    """
    logger.info("Attempting to connect to Snowflake...")
    try:
        connect_params = {
            "user": env_vars["SNOWFLAKE_USER"],
            "password": env_vars["SNOWFLAKE_PASSWORD"],
            "account": env_vars["SNOWFLAKE_ACCOUNT"],
            "warehouse": env_vars["SNOWFLAKE_WAREHOUSE"],
            "database": env_vars["SNOWFLAKE_DATABASE"],
            "schema": env_vars["SNOWFLAKE_SCHEMA"],
        }
        if env_vars.get("SNOWFLAKE_ROLE"):
            connect_params["role"] = env_vars["SNOWFLAKE_ROLE"]

        conn = snowflake.connector.connect(**connect_params)
        logger.info("Successfully connected to Snowflake.")
        return conn
    except Exception as e:
        logger.error(f"Failed to connect to Snowflake: {e}")
        raise

def fetch_user_permissions(conn):
    """
    Executes a query to retrieve user roles and permissions from Snowflake.
    We query the SNOWFLAKE.ACCOUNT_USAGE.GRANTS_TO_USERS view, which is standard for auditing.
    """
    query = """
        SELECT
            GRANTEE_NAME AS USER_NAME,
            ROLE AS GRANTED_ROLE,
            GRANTED_ON AS GRANTED_DATE,
            GRANTED_BY
        FROM SNOWFLAKE.ACCOUNT_USAGE.GRANTS_TO_USERS
        WHERE DELETED_ON IS NULL
        ORDER BY USER_NAME, ROLE;
    """
    
    logger.info("Executing query to fetch user permissions...")
    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute(query)
        results = cursor.fetchall()
        columns = [col[0] for col in cursor.description]
        logger.info(f"Successfully retrieved {len(results)} permission records.")
        return columns, results
    except Exception as e:
        logger.error(f"Failed to execute query: {e}")
        raise
    finally:
        if cursor:
            cursor.close()

def export_to_csv(columns, data, output_dir="exports"):
    """
    Exports the retrieved data to a CSV file.
    """
    os.makedirs(output_dir, exist_ok=True)
        
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"snowflake_permissions_{timestamp}.csv"
    filepath = os.path.join(output_dir, filename)
    
    logger.info(f"Exporting data to {filepath}...")
    try:
        with open(filepath, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(columns)  # Write the header
            writer.writerows(data)    # Write the data rows
            
        logger.info("Data export completed successfully.")
    except Exception as e:
        logger.error(f"Failed to write to CSV file: {e}")
        raise

    return filepath

def main():
    """
    Main execution function orchestrating the script's workflow.
    """
    logger.info("Starting Snowflake Permissions Exporter script...")
    conn = None
    
    try:
        # Step 1: Load configurations
        env_vars = load_environment_variables()
        
        # Step 2: Connect to the database
        conn = connect_to_snowflake(env_vars)
        
        # Step 3: Fetch the data
        columns, data = fetch_user_permissions(conn)
        
        # Step 4: Export to CSV
        if data:
            filepath = export_to_csv(columns, data)
            logger.info(f"Permissions exported to: {filepath}")
        else:
            logger.warning("No data found to export.")

    except Exception as e:
        logger.error(f"Script execution failed: {e}")
        sys.exit(1)
    finally:
        # Step 5: Always ensure the connection is closed
        if conn:
            conn.close()
            logger.info("Snowflake connection closed.")
        logger.info("Script execution finished.")

if __name__ == "__main__":
    main()
