# Databricks notebook source
# MAGIC %md
# MAGIC
# MAGIC <div style="text-align: center; line-height: 0; padding-top: 9px;">
# MAGIC   <img
# MAGIC     src="https://databricks.com/wp-content/uploads/2018/03/db-academy-rgb-1200px.png"
# MAGIC     alt="Databricks Learning"
# MAGIC   >
# MAGIC </div>
# MAGIC

# COMMAND ----------

# MAGIC %md
# MAGIC # Demo - Build Agent Tools and Prototype with AI Playground
# MAGIC
# MAGIC In this demo, you'll learn how to create custom tools for AI agents using Unity Catalog functions. You will build both SQL and Python functions that can serve as tools for intelligent customer service agents, and test them to ensure they work properly.
# MAGIC ### Learning Objectives
# MAGIC _By the end of this demo, you will be able to:_
# MAGIC - Create a Unity Catalog (UC) SQL function.
# MAGIC   - Define input, output, and descriptions for tools for agentic use cases.
# MAGIC - Use the Notebook for preliminary testing of UC functions and the Playground for agentic testing.

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC ## Demo Scenario
# MAGIC
# MAGIC You are building an intelligent customer service agent for an e-commerce company. The agent needs to handle customer inquiries about returns, refunds, and product support. To make the agent effective, you'll create specialized tools that can:
# MAGIC
# MAGIC - Access customer service data to retrieve recent return requests
# MAGIC - Look up company policies to ensure compliance with business rules
# MAGIC - Review customer order history to determine eligibility for returns
# MAGIC - Search product documentation to provide technical support
# MAGIC
# MAGIC This scenario demonstrates how to combine structured data queries with unstructured document search to create a comprehensive customer service solution using Unity Catalog functions as agent tools.
# MAGIC
# MAGIC
# MAGIC <div style="
# MAGIC   border-left: 4px solid #f44336;
# MAGIC   background: #ffebee;
# MAGIC   padding: 14px 18px;
# MAGIC   border-radius: 4px;
# MAGIC   margin: 16px 0;
# MAGIC ">
# MAGIC   <strong style="display:block; color:#c62828; margin-bottom:6px; font-size: 1.1em;">Prerequisites</strong>
# MAGIC   <div style="color:#333;">
# MAGIC If you have not done so, please complete <strong>Get Started with AI Agent on Databricks</strong> This will help you understand the various UC and Workspace assets that were created as a part of the workspace setup with Vocareum.
# MAGIC   </div>
# MAGIC </div>

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC ## REQUIRED - SELECT A COMPUTE ENVIRONMENT
# MAGIC
# MAGIC <div style="border-left: 4px solid #f44336; background: #ffebee; padding: 16px 20px; border-radius: 4px; margin: 16px 0;">
# MAGIC <div style="display: flex; align-items: flex-start; gap: 12px;">
# MAGIC <div>
# MAGIC <strong style="color: #c62828; font-size: 1.1em;">Select Compute</strong>
# MAGIC <p style="margin: 8px 0 0 0; color: #333;">Before starting this notebook, select the required compute environment listed below.</p>
# MAGIC <ul style="margin: 12px 0 0 16px; color: #333;">
# MAGIC <li><strong>Serverless Compute, Version 5</strong> — <a href="https://docs.databricks.com/aws/en/compute/serverless/dependencies#-select-an-environment-version" style="color: #1976d2; text-decoration: underline;">How to select an environment version</a></li>
# MAGIC </ul>
# MAGIC <p style="margin: 8px 0 0 0; color: #333;"><strong>NOTE:</strong> This notebook was <strong>developed and tested using Serverless V5</strong>. Other compute options may work but are not guaranteed to behave the same or support all features demonstrated.</p>
# MAGIC </div>
# MAGIC </div>
# MAGIC </div>

# COMMAND ----------

# MAGIC %md
# MAGIC ## REQUIRED - Classroom Setup
# MAGIC
# MAGIC Run the following cell to configure your working environment for this notebook.
# MAGIC
# MAGIC **NOTE:** The `DA` object is only used in Databricks Academy courses and is not available outside of these courses. It will dynamically reference the information needed to run the course in your environment.

# COMMAND ----------

# MAGIC %run "../../Includes/Classroom-Setup-2.2"

# COMMAND ----------

# MAGIC %md
# MAGIC Run the cell below to view your default catalog and schema. Notice that your default catalog is your unique labuser catalog and your default schema.
# MAGIC
# MAGIC **NOTE**: The default catalog and schema are pre-configured for you to avoid the need to specify the three-level name when writing your tables to your **labuser** schema (i.e., catalog.schema.table).

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT current_catalog(), current_schema()

# COMMAND ----------

# MAGIC %md
# MAGIC ## A. Explore the Dataset.
# MAGIC
# MAGIC This demonstration will focus on the dataset **cust_service_data** (located in schema **dbacademy.datasets**)  and creating a SQL function an Agent can use with this dataset. Run the next cell to see the Delta table **cust_service_data**.

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM dbacademy.datasets.cust_service_data

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC ## B. How To Create Structured SQL Functions as Agent Tools
# MAGIC Now that we understand how our data looks, let's create some useful tools needed for our agent that can be used with these datasets. When creating tools for agents, you will use various tool types. 
# MAGIC
# MAGIC Common types of agent tools include:
# MAGIC - **Structured data retrieval tools**: Query structured data sources like SQL tables.
# MAGIC - **Unstructured data retrieval tools**: Query unstructured data sources like document collections to perform retrieval augmented generation.
# MAGIC - **Custom tools**: Custom Python code that can be used by the agent. A simple example would be a function that returns today's date.
# MAGIC - **Code interpreter tools**: Allow agents to run arbitrary Python code.
# MAGIC - **External connection tools**: Connect to external services and APIs to fetch data or perform tasks.
# MAGIC
# MAGIC In this section, we will start by creating two tools: **structured** and **unstructured data retrieval** tools. Each tool (written in SQL) will have a specific purpose in helping with customer requests. The other tools mentioned above are outside the scope of this course. 
# MAGIC
# MAGIC
# MAGIC <div style="border-left: 4px solid #1976d2; background: #e3f2fd; padding: 16px 20px; border-radius: 4px; margin: 16px 0;">
# MAGIC   <div style="display: flex; align-items: flex-start; gap: 12px;">
# MAGIC     <div>
# MAGIC       <strong style="color: #0d47a1; font-size: 1.1em;">
# MAGIC         Location of UC Tools</code>
# MAGIC       </strong>
# MAGIC       <p>We will be writing our tools to the default schema in the labuser catalog (<code>labuser_XXX.default</code>), while our datasets are referenced in the <strong>datasets</strong> catalog.
# MAGIC       </p>
# MAGIC     </div>
# MAGIC   </div>
# MAGIC </div>
# MAGIC
# MAGIC

# COMMAND ----------

# MAGIC %md
# MAGIC 1. Let's begin by making sure we are working in the correct catalog and schema. Run the next cell to point to the default schema in our lab catalog.

# COMMAND ----------

# MAGIC %sql
# MAGIC USE CATALOG IDENTIFIER(DA.catalog_name);
# MAGIC USE SCHEMA default;

# COMMAND ----------

# MAGIC %md
# MAGIC ### B1. Adding a Structured Data Retrieval Tool 
# MAGIC #### Get Latest Return in the Queue
# MAGIC
# MAGIC After running through the introductory Notebook for this course **[Get Started with AI Agent on Databricks]($./2.1 - Get Started with AI Agent on Databricks)**, you now have better understanding of the SQL functions created where they are stored. 
# MAGIC
# MAGIC Let's now create a function that identifies and retrieves the most recent return request from the ticketing or returns system. To demonstrate the syntax used for creating a function for structured data, let's breakdown the next cell line to better understand what is happening with the query. 
# MAGIC
# MAGIC - `CREATE OR REPLACE FUNCTION get_latest_return()`: This line defines a new function called `get_latest_return`. If an existing function with this name already exists, it will be replaced. No arguments are required to call this function—a key sign it's intended as a simple lookup.
# MAGIC - `RETURNS TABLE(
# MAGIC   purchase_date DATE, issue_category STRING, issue_description STRING, name STRING
# MAGIC )`: This statement tells us the function will output a table. Instead of a single value, it returns one or more rows—each with a fixed set of columns described next.
# MAGIC - `COMMENT 'Returns the most recent customer service interaction, such as returns.'`: This adds a helpful comment to the function's definition—anyone using this function in the future can see at a glance what its main purpose is.
# MAGIC - `RETURN (
# MAGIC   SELECT 
# MAGIC     CAST(date_time AS DATE) AS purchase_date,
# MAGIC     issue_category,
# MAGIC     issue_description,
# MAGIC     name
# MAGIC   FROM datasets.cust_service_data
# MAGIC   ORDER BY date_time DESC
# MAGIC   LIMIT 1
# MAGIC )`: Begins the SQL statement that the function executes. This is the query whose output becomes the function's result.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Create a function to get the latest return request
# MAGIC CREATE OR REPLACE FUNCTION get_latest_return()
# MAGIC RETURNS TABLE(
# MAGIC   purchase_date DATE, issue_category STRING, issue_description STRING, name STRING
# MAGIC )
# MAGIC COMMENT 'Returns the most recent customer service interaction, such as returns.'
# MAGIC RETURN (
# MAGIC   SELECT 
# MAGIC     CAST(date_time AS DATE) AS purchase_date,
# MAGIC     issue_category,
# MAGIC     issue_description,
# MAGIC     name
# MAGIC   FROM dbacademy.datasets.cust_service_data
# MAGIC   WHERE issue_category = 'Returns'
# MAGIC   ORDER BY date_time DESC
# MAGIC   LIMIT 5
# MAGIC );

# COMMAND ----------

# MAGIC %md
# MAGIC 1. Let's run a quick test on our function (which is really just a SQL query). Notice the syntax here is to call the function as `FROM <function_name>()`.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Test the get_latest_return function
# MAGIC SELECT * 
# MAGIC FROM get_latest_return();

# COMMAND ----------

# MAGIC %md
# MAGIC ### B2. Adding an Unstructured Data Retrieval tool
# MAGIC #### Search Product Documentation with VS
# MAGIC Next, we will create a search tool (written in SQL) that will search _unstructured_ product documentation. Note that this is based on [cosine similarity search](https://en.wikipedia.org/wiki/Cosine_similarity).
# MAGIC
# MAGIC This tool searches through product documentation to help with technical support and troubleshooting. When customers have issues with specific products, agents can use this tool to quickly find relevant documentation, setup instructions, or troubleshooting guides.
# MAGIC
# MAGIC **This function uses a vector search endpoint. A vector search endpoint is created and product documentation is indexed in the lab setup file.**

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Create a function to search product documentation using vector search
# MAGIC CREATE OR REPLACE FUNCTION search_product_docs(
# MAGIC   search_term STRING COMMENT 'Search term for finding relevant product documentation'
# MAGIC )
# MAGIC RETURNS TABLE
# MAGIC COMMENT 'Searches product documentation using vector search to retrieve relevant documentation excerpts for troubleshooting and support. This should be used to search by product as each product has its own documentation.'
# MAGIC RETURN(
# MAGIC   SELECT
# MAGIC     product_name,
# MAGIC     indexed_doc as doc
# MAGIC   FROM
# MAGIC     vector_search(
# MAGIC       index => 'dbacademy.datasets.product_docs_index',
# MAGIC       query => search_term,
# MAGIC       num_results => 1
# MAGIC   )
# MAGIC );

# COMMAND ----------

# MAGIC %md
# MAGIC To test the function, let's search by product. Note that we don't need to provide the exact product name, as vector search will be based on similarity search.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Test the search_product_docs function
# MAGIC SELECT product_name 
# MAGIC FROM search_product_docs('stream master');

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC ## C. Enabling Tooling in AI Playground
# MAGIC Now we will enable tooling in the AI Playground.
# MAGIC ### 1. Open the AI Playground
# MAGIC
# MAGIC 1. In the Databricks workspace, navigate to **Playground** via the left-hand navigation pane under **AI/ML**.
# MAGIC 2. Select an LLM model—be sure it has the **“Tools enabled”** label to allow tool activation. For example, select **GPT-5.4**. _Note the tool icon next to the model selection._
# MAGIC
# MAGIC ### 2. Add Tools to Your Agent
# MAGIC After selecting your agent, you can now add a tool in the Playground. Here is an image for reference: 
# MAGIC
# MAGIC <img src="../../Includes/images/tool-select.png" alt="Tool Selection" width="600"/>
# MAGIC
# MAGIC
# MAGIC 1. In the **Tools** menu select **Add**. 
# MAGIC 1. Select **+ Add tool**.
# MAGIC 1. Under the  **UC Function** tab, click the dropdown menu labeled **Add hosted function**.
# MAGIC     - Select `<labuserXXXXXXXX_XXXXXXXXXX>.default.search_product_docs`
# MAGIC     - Click on **Save**.
# MAGIC     - Repeat for `get_latest_return`,`get_return_policy`  and `get_service_history`
# MAGIC
# MAGIC 1. **Test the Functions**
# MAGIC    - In the chat window, type a prompt that would require the agent to use one or more of your tools.  
# MAGIC      Example prompts:
# MAGIC      - “Show me the latest customer return.”
# MAGIC      - “I want to return the product I purchased recently.”
# MAGIC    - The agent doesn't know your account, so it will ask for your email. Provide the email for `nicolas.pelaez@example.com` as an example. When asked about the product, use `bluetooth headphone` and it should return the right order.
# MAGIC    - Follow the conversation and see if you are eligible for return or not.
# MAGIC
# MAGIC 5. **Review the Output**
# MAGIC    - Check the agent’s response and verify that the output matches the expected results from your functions.
# MAGIC
# MAGIC 6. **Compare Model Responses (Optional)**
# MAGIC    - You can add multiple endpoints or models to compare how different LLMs use your tools.
# MAGIC
# MAGIC 7. **Export Your Agent (Optional)**
# MAGIC    - After testing, you can export your agent setup to a Python notebook for further development or deployment.
# MAGIC    - Navigate to **Get code** at the top of the AI Playground. 
# MAGIC       1. Select **Create Agent Notebook**.
# MAGIC       1. This will open a new window showing you pre-generated Python code. 
# MAGIC          - Selecting **Create Agent Notebook** creates a new directory in your user notebook with path **Workspace/Users/labuserXX_XXX/Agent databricks_<model_name><date_and_time>**, for example, **Agent databricks-gpt-5-4 2026-03-23 17:06:23**.
# MAGIC       1. Inspect the notebook and read the description of what the notebook accomplishes. It is very similar to our `driver` notebook mentioned above, but our notebook has been specially configured for this lab environment.
# MAGIC
# MAGIC ### 3. (Optional) Tool Testing with Databricks Managed MCP Server
# MAGIC Alternatively, we can test specific tools by going to **Agents** on the left side menu. 
# MAGIC 1. Click on **MCP Servers** tab in the **Agents** menu
# MAGIC 1. Here you will find UC-registered tools. Click on your tool, e.g. **labuserXX_XXX.default**.
# MAGIC 1. Here you will find your complete list of tools along with descriptions. At the top right you will see **Try in Playground**. Click it.
# MAGIC 1. This will take you to the familiar **Playground** but notice you now have all your tools equipped. 
# MAGIC    - You will see **Tools (1)** at the top next to a default model selection, e.g. GPT-5.4. 
# MAGIC    - Click on the dropdown menu for **Tools (1)**. Here you will see **MCP Servers** selected of the form **labuserXX_XXX.default** meaning you are brining in all the tools registeredto the schema **default**.
# MAGIC
# MAGIC <div style="border-left: 4px solid #1976d2; background: #e3f2fd; padding: 16px 20px; border-radius: 4px; margin: 16px 0;">
# MAGIC   <div style="display: flex; align-items: flex-start; gap: 12px;">
# MAGIC     <div>
# MAGIC       <strong style="color: #0d47a1; font-size: 1.1em;">
# MAGIC         What is MCP?</code>
# MAGIC       </strong>
# MAGIC       <p>
# MAGIC       Model Context Protocal (MCP), which is an open source standard that connects AI agents to tools, resources, prompts, and other contextual information, and Databricks managed MCP servers fall outside the scope of this course. You can read more
# MAGIC         <a href="https://docs.databricks.com/aws/en/generative-ai/mcp/">
# MAGIC           here
# MAGIC         </a>
# MAGIC         .
# MAGIC       </p>
# MAGIC     </div>
# MAGIC   </div>
# MAGIC </div>

# COMMAND ----------

# MAGIC %md
# MAGIC ## Conclusion
# MAGIC
# MAGIC In this demonstration, you learned reviewed the underlying datasets you will be using with your agent in the Playground. You also created two UC functions from scratch and tested them in a Databricks notebook. One of these functions uses SQL for retrieving structured data and the other uses Databricks Vector Search for retrieving information from another dataset. Finally, you tested your newly created function along with other SQL functions that already existed in the Playground for retrieval by your agent.

# COMMAND ----------

# MAGIC %md
# MAGIC &copy; 2026 Databricks, Inc. All rights reserved. Apache, Apache Spark, Spark, the Spark Logo, Apache Iceberg, Iceberg, and the Apache Iceberg logo are trademarks of the <a href="https://www.apache.org/" target="_blank">Apache Software Foundation</a>.<br/><br/><a href="https://databricks.com/privacy-policy" target="_blank">Privacy Policy</a> | <a href="https://databricks.com/terms-of-use" target="_blank">Terms of Use</a> | <a href="https://help.databricks.com/" target="_blank">Support</a>