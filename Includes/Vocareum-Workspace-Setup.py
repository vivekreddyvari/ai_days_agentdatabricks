# Databricks notebook source
!pip install -U -qqq unitycatalog-ai[databricks]
dbutils.library.restartPython()

# COMMAND ----------

# MAGIC %run ./Classroom-Setup-Common

# COMMAND ----------

function_dict = {
    "get_service_history": f"""
    -- Create a function to get service history by user
    CREATE OR REPLACE FUNCTION get_service_history(
    user_email STRING COMMENT 'User email to retrieve order history'
    )
    RETURNS TABLE (
    returns_last_12_months INT,
    issue_category STRING, 
    todays_date DATE
    )
    COMMENT 'This takes the user_name of a customer as an input and returns the number of returns and the issue category'
    LANGUAGE SQL
    RETURN(
    SELECT count(*) as returns_last_12_months, issue_category, now() as todays_date
    FROM dbacademy.datasets.cust_service_data 
    WHERE email = user_email
    GROUP BY issue_category
    );
            """,
    "get_return_policy": f"""
    -- Create a function to retrieve company policy details
    CREATE OR REPLACE FUNCTION get_return_policy(
    policy_name STRING COMMENT 'Policy name to return. Example policies: Account Cancellation Policy, Exchange Policy, Refund Policy, Warranty Policy, Privacy Policy, Return Policy'
    )
    RETURNS TABLE (
    policy           STRING,
    policy_details   STRING,
    last_updated     DATE
    )
    COMMENT 'Returns the details of the Return Policy'
    LANGUAGE SQL
    RETURN (
    SELECT
    policy,
    policy_details,
    last_updated
    FROM dbacademy.datasets.policies
    WHERE policy = policy_name
    LIMIT 1
    );
    """
}

# COMMAND ----------

# def check_if_lab_user():
#     username = spark.sql("SELECT current_user()").collect()[0][0]
#     # Find if user is labuser
#     return username, username.startswith('labuser')

# def clean_uc_functions(function_dict: dict):
#     function_list = list(function_dict.keys())

#     username, check_if_lab_user_bool = check_if_lab_user()
#     for function in function_list: 
#         print(function)
#         if check_if_lab_user_bool:
#             pass 
#         else:
#             print("You are in a Dev environment")
#             print("Cleaning UC assets for testing.")
#             spark.sql(f'DROP FUNCTION IF EXISTS `{DA.catalog_name}.{DA.schema_name}.{function}`')
#             print("✅ Successfully cleaned out UC functions.")

# COMMAND ----------

def function_creation_check(function_name:str, sql_query: str):
    try:
        spark.sql(sql_query)
        print(f"✅ Function {function_name} created successfully")
    except:
        print(f"❌ Failed to create function {function_name}")

# COMMAND ----------

# clean_uc_functions(function_dict)

# COMMAND ----------

function_list = list(function_dict.keys())
for function in function_list:
    function_creation_check(function, function_dict[function])