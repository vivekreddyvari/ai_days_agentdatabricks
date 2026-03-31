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

# MAGIC %md-sandbox
# MAGIC # Lab - Creating Tools and Testing in the Playground
# MAGIC
# MAGIC ## Overview
# MAGIC
# MAGIC In this lab, you will explore how to create and register agent tools in Databricks to streamline customer service workflows. By combining structured tools (such as retrieving a customer's interaction history) with unstructured tools (like searching product documentation through vector search), you will see how AI can automate common support tasks. The exercise walks you through building Unity Catalog functions, testing them in the AI Playground, and observing how different models leverage your tools to provide accurate, context-aware answers.
# MAGIC
# MAGIC ## Learning Objectives
# MAGIC
# MAGIC By the end of this lab, you will be able to:
# MAGIC
# MAGIC 1. **Create structured tools** using Unity Catalog functions to retrieve customer interaction history
# MAGIC 2. **Build unstructured tools** that leverage vector search for product documentation retrieval
# MAGIC 3. **Test and validate** custom tools in Databricks SQL
# MAGIC 4. **Register and enable tools** for use within the AI Playground
# MAGIC 5. **Interact with an AI agent** that uses your tools to handle real-world customer service workflows
# MAGIC 6. **Compare model responses** and optionally export your agent setup for deployment
# MAGIC
# MAGIC <div style="border-left: 4px solid #f44336; background: #ffebee; padding: 16px 20px; border-radius: 4px; margin: 16px 0;">
# MAGIC <div style="display: flex; align-items: flex-start; gap: 12px;">
# MAGIC <div>
# MAGIC <strong style="color: #c62828; font-size: 1.1em;">Prerequisites</strong>
# MAGIC <p style="margin: 8px 0 0 0; color: #333;">Complete <strong>Build Agent Tools and Prototype with AI Playground</strong> before proceeding. This will help you understand the various UC and workspace assets created as part of the workspace setup.</p>
# MAGIC </div>
# MAGIC </div>
# MAGIC </div>

# COMMAND ----------

# MAGIC %md
# MAGIC ## Lab Scenario: Empowering Customer Service Representatives
# MAGIC
# MAGIC Customer service representatives at your company handle a high volume of support requests every day. To provide excellent service, they need to quickly review each customer's past support history and access detailed product documentation to answer questions and resolve issues. However, searching for this information manually is time-consuming and can lead to delays or inconsistent answers.
# MAGIC
# MAGIC As a data and AI specialist, your goal is to empower the support team by building an intelligent agent that streamlines their workflow. This agent will allow customer service reps to instantly retrieve a customer's interaction history and search product manuals for troubleshooting steps or technical details. By automating these tasks, you'll help the team respond faster, improve accuracy, and deliver a better customer experience.
# MAGIC
# MAGIC In this lab, you'll design, build, and test this AI-powered assistant using real customer service datasets and Databricks tools.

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

# MAGIC %run "../../Includes/Classroom-Setup-3.2L"

# COMMAND ----------

# MAGIC %md
# MAGIC Run the cell below to view your default catalog and schema. Notice that your default catalog is your unique labuser catalog and your default schema.
# MAGIC
# MAGIC **NOTE:** The default catalog and schema are pre-configured for you to avoid the need to specify the three-level name when writing your tables to your **labuser** schema (i.e., `catalog.schema.table`).

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT current_catalog(), current_schema()

# COMMAND ----------

# MAGIC %md
# MAGIC ## A. Create Structured and Unstructured Tools

# COMMAND ----------

# MAGIC %md
# MAGIC ### A1. Create a Structured Tool
# MAGIC
# MAGIC Unity Catalog functions can serve as structured agent tools that query Delta tables and return typed results. In this task, you will create a SQL function called `get_customer_interactions` that retrieves a customer's recent support history based on their email address.
# MAGIC
# MAGIC The function should:
# MAGIC 1. Accept a `customer_email` parameter of type `STRING`
# MAGIC 2. Return a table with columns for `interaction_date`, `issue_category`, `issue_description`, and `customer_name`
# MAGIC 3. Query `dbacademy.datasets.cust_service_data`, filtering by email and returning the 5 most recent interactions

# COMMAND ----------

# MAGIC %sql
# MAGIC -- TODO
# MAGIC ---- TASK 1: Create a function to retrieve customer interaction history
# MAGIC ---- There are multiple <FILL_IN> markings in the code below. These highlight the critical components needed to create a SQL function.
# MAGIC <FILL_IN> get_customer_interactions(
# MAGIC   customer_email <FILL_IN> 'Email address of the customer to retrieve interaction history for'
# MAGIC )
# MAGIC <FILL_IN> (
# MAGIC   interaction_date   DATE,
# MAGIC   issue_category     STRING,
# MAGIC   issue_description  STRING,
# MAGIC   customer_name      STRING
# MAGIC )
# MAGIC <FILL_IN> 'Retrieves interaction history for a specific customer including dates, categories, and descriptions'
# MAGIC LANGUAGE <FILL_IN>
# MAGIC <FILL_IN> (
# MAGIC   SELECT
# MAGIC     CAST(date_time AS DATE) as interaction_date,
# MAGIC     issue_category,
# MAGIC     issue_description,
# MAGIC     name as customer_name
# MAGIC   FROM dbacademy.datasets.cust_service_data
# MAGIC   WHERE email = customer_email
# MAGIC   ORDER BY date_time DESC
# MAGIC   LIMIT 5
# MAGIC );

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC ##### Task A1.1: Create a Structured Tool — ANSWER
# MAGIC <details>
# MAGIC <summary>EXPAND FOR SOLUTION CODE</summary>
# MAGIC <button onclick="copyBlockA1()">Copy to clipboard</button>
# MAGIC
# MAGIC <pre id="copy-block-a1" style="font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', 'Courier New', monospace; border:1px solid #e5e7eb; border-radius:10px; background:#f8fafc; padding:14px 16px; font-size:0.85rem; line-height:1.35; white-space:pre;">
# MAGIC <code>
# MAGIC <!-------------------ADD SOLUTION CODE BELOW------------------->
# MAGIC CREATE OR REPLACE FUNCTION get_customer_interactions(
# MAGIC   customer_email STRING COMMENT 'Email address of the customer to retrieve interaction history for'
# MAGIC )
# MAGIC RETURNS TABLE (
# MAGIC   interaction_date   DATE,
# MAGIC   issue_category     STRING,
# MAGIC   issue_description  STRING,
# MAGIC   customer_name      STRING
# MAGIC )
# MAGIC COMMENT 'Retrieves interaction history for a specific customer including dates, categories, and descriptions'
# MAGIC LANGUAGE SQL
# MAGIC RETURN (
# MAGIC   SELECT
# MAGIC     CAST(date_time AS DATE) as interaction_date,
# MAGIC     issue_category,
# MAGIC     issue_description,
# MAGIC     name as customer_name
# MAGIC   FROM dbacademy.datasets.cust_service_data
# MAGIC   WHERE email = customer_email
# MAGIC   ORDER BY date_time DESC
# MAGIC   LIMIT 5
# MAGIC );
# MAGIC <!-------------------END SOLUTION CODE------------------->
# MAGIC </code></pre>
# MAGIC
# MAGIC <script>
# MAGIC function copyBlockA1() {
# MAGIC   const el = document.getElementById("copy-block-a1");
# MAGIC   if (!el) return;
# MAGIC   const text = el.innerText;
# MAGIC   if (navigator.clipboard && navigator.clipboard.writeText) {
# MAGIC     navigator.clipboard.writeText(text)
# MAGIC       .then(() => alert("Copied to clipboard"))
# MAGIC       .catch(err => { console.error("Clipboard write failed:", err); fallbackCopyA1(text); });
# MAGIC   } else { fallbackCopyA1(text); }
# MAGIC }
# MAGIC function fallbackCopyA1(text) {
# MAGIC   const textarea = document.createElement("textarea");
# MAGIC   textarea.value = text;
# MAGIC   textarea.style.position = "fixed";
# MAGIC   textarea.style.left = "-9999px";
# MAGIC   document.body.appendChild(textarea);
# MAGIC   textarea.select();
# MAGIC   try { document.execCommand("copy"); alert("Copied to clipboard"); }
# MAGIC   catch (err) { console.error("Fallback copy failed:", err); alert("Could not copy to clipboard. Please copy manually."); }
# MAGIC   finally { document.body.removeChild(textarea); }
# MAGIC }
# MAGIC </script>
# MAGIC </details>

# COMMAND ----------

# MAGIC %md
# MAGIC Let's test your structured tool by querying it with a known customer email:

# COMMAND ----------

# MAGIC %sql
# MAGIC -- TODO
# MAGIC ---- Test the customer interaction function
# MAGIC SELECT * FROM <FILL_IN>("nicolas.pelaez@example.com");

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC ##### Task A1.2: Test the Structured Tool — ANSWER
# MAGIC <details>
# MAGIC <summary>EXPAND FOR SOLUTION CODE</summary>
# MAGIC <button onclick="copyBlockA12()">Copy to clipboard</button>
# MAGIC
# MAGIC <pre id="copy-block-a12" style="font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', 'Courier New', monospace; border:1px solid #e5e7eb; border-radius:10px; background:#f8fafc; padding:14px 16px; font-size:0.85rem; line-height:1.35; white-space:pre;">
# MAGIC <code>
# MAGIC <!-------------------ADD SOLUTION CODE BELOW------------------->
# MAGIC -- Test the customer interaction function
# MAGIC SELECT * FROM get_customer_interactions("nicolas.pelaez@example.com");
# MAGIC <!-------------------END SOLUTION CODE------------------->
# MAGIC </code></pre>
# MAGIC
# MAGIC <script>
# MAGIC function copyBlockA12() {
# MAGIC   const el = document.getElementById("copy-block-a12");
# MAGIC   if (!el) return;
# MAGIC   const text = el.innerText;
# MAGIC   if (navigator.clipboard && navigator.clipboard.writeText) {
# MAGIC     navigator.clipboard.writeText(text)
# MAGIC       .then(() => alert("Copied to clipboard"))
# MAGIC       .catch(err => { console.error("Clipboard write failed:", err); fallbackCopyA12(text); });
# MAGIC   } else { fallbackCopyA12(text); }
# MAGIC }
# MAGIC function fallbackCopyA12(text) {
# MAGIC   const textarea = document.createElement("textarea");
# MAGIC   textarea.value = text;
# MAGIC   textarea.style.position = "fixed";
# MAGIC   textarea.style.left = "-9999px";
# MAGIC   document.body.appendChild(textarea);
# MAGIC   textarea.select();
# MAGIC   try { document.execCommand("copy"); alert("Copied to clipboard"); }
# MAGIC   catch (err) { console.error("Fallback copy failed:", err); alert("Could not copy to clipboard. Please copy manually."); }
# MAGIC   finally { document.body.removeChild(textarea); }
# MAGIC }
# MAGIC </script>
# MAGIC </details>

# COMMAND ----------

# MAGIC %md
# MAGIC ### A2. Create an Unstructured Agent Tool
# MAGIC
# MAGIC In addition to structured SQL queries, agents can use vector search to retrieve relevant unstructured content such as product manuals or support guides. In this task, you will create a SQL function called `search_product_docs` that wraps a vector search index and returns the most relevant documentation excerpts for a given search query.
# MAGIC
# MAGIC The function should:
# MAGIC 1. Accept a `search_query` parameter of type `STRING`
# MAGIC 2. Return a table with `product_name` and `doc_content` columns
# MAGIC 3. Use the `vector_search()` TVF against the `dbacademy.datasets.product_docs_index` index, returning 2 results

# COMMAND ----------

# MAGIC %sql
# MAGIC -- TODO
# MAGIC ---- TASK 2: Create a vector search function for product documentation
# MAGIC ---- There are multiple <FILL_IN> markings in the code below. These highlight the critical components needed to create a SQL function.
# MAGIC <FILL_IN> search_product_docs(
# MAGIC   search_query STRING COMMENT 'Search term for finding relevant product documentation and troubleshooting guides'
# MAGIC )
# MAGIC <FILL_IN> (
# MAGIC   product_name STRING,
# MAGIC   doc_content  STRING
# MAGIC )
# MAGIC <FILL_IN> 'Searches product documentation using vector search to find relevant troubleshooting information'
# MAGIC <FILL_IN>(
# MAGIC   SELECT
# MAGIC     product_name,
# MAGIC     indexed_doc as doc_content
# MAGIC   FROM
# MAGIC     vector_search(
# MAGIC       <FILL_IN> => 'dbacademy.datasets.product_docs_index',
# MAGIC       <FILL_IN> => search_query,
# MAGIC       num_results => 2
# MAGIC     )
# MAGIC );

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC ##### Task A2.1: Create an Unstructured Agent Tool — ANSWER
# MAGIC <details>
# MAGIC <summary>EXPAND FOR SOLUTION CODE</summary>
# MAGIC <button onclick="copyBlockA21()">Copy to clipboard</button>
# MAGIC
# MAGIC <pre id="copy-block-a21" style="font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', 'Courier New', monospace; border:1px solid #e5e7eb; border-radius:10px; background:#f8fafc; padding:14px 16px; font-size:0.85rem; line-height:1.35; white-space:pre;">
# MAGIC <code>
# MAGIC <!-------------------ADD SOLUTION CODE BELOW------------------->
# MAGIC CREATE OR REPLACE FUNCTION search_product_docs(
# MAGIC   search_query STRING COMMENT 'Search term for finding relevant product documentation and troubleshooting guides'
# MAGIC )
# MAGIC RETURNS TABLE (
# MAGIC   product_name STRING,
# MAGIC   doc_content  STRING
# MAGIC )
# MAGIC COMMENT 'Searches product documentation using vector search to find relevant troubleshooting information'
# MAGIC RETURN(
# MAGIC   SELECT
# MAGIC     product_name,
# MAGIC     indexed_doc as doc_content
# MAGIC   FROM
# MAGIC     vector_search(
# MAGIC       index => 'dbacademy.datasets.product_docs_index',
# MAGIC       query => search_query,
# MAGIC       num_results => 2
# MAGIC     )
# MAGIC );
# MAGIC <!-------------------END SOLUTION CODE------------------->
# MAGIC </code></pre>
# MAGIC
# MAGIC <script>
# MAGIC function copyBlockA21() {
# MAGIC   const el = document.getElementById("copy-block-a21");
# MAGIC   if (!el) return;
# MAGIC   const text = el.innerText;
# MAGIC   if (navigator.clipboard && navigator.clipboard.writeText) {
# MAGIC     navigator.clipboard.writeText(text)
# MAGIC       .then(() => alert("Copied to clipboard"))
# MAGIC       .catch(err => { console.error("Clipboard write failed:", err); fallbackCopyA21(text); });
# MAGIC   } else { fallbackCopyA21(text); }
# MAGIC }
# MAGIC function fallbackCopyA21(text) {
# MAGIC   const textarea = document.createElement("textarea");
# MAGIC   textarea.value = text;
# MAGIC   textarea.style.position = "fixed";
# MAGIC   textarea.style.left = "-9999px";
# MAGIC   document.body.appendChild(textarea);
# MAGIC   textarea.select();
# MAGIC   try { document.execCommand("copy"); alert("Copied to clipboard"); }
# MAGIC   catch (err) { console.error("Fallback copy failed:", err); alert("Could not copy to clipboard. Please copy manually."); }
# MAGIC   finally { document.body.removeChild(textarea); }
# MAGIC }
# MAGIC </script>
# MAGIC </details>

# COMMAND ----------

# MAGIC %md
# MAGIC Let's test your unstructured search tool by querying it with a product-related term:

# COMMAND ----------

# MAGIC %sql
# MAGIC -- TODO
# MAGIC ---- Test the product documentation search
# MAGIC SELECT
# MAGIC   product_name,
# MAGIC   LEFT(doc_content, 200) as doc_preview
# MAGIC FROM <FILL_IN>('bluetooth headphone connection');

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC ##### Task A2.2: Test the Unstructured Tool — ANSWER
# MAGIC <details>
# MAGIC <summary>EXPAND FOR SOLUTION CODE</summary>
# MAGIC <button onclick="copyBlockA22()">Copy to clipboard</button>
# MAGIC
# MAGIC <pre id="copy-block-a22" style="font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', 'Courier New', monospace; border:1px solid #e5e7eb; border-radius:10px; background:#f8fafc; padding:14px 16px; font-size:0.85rem; line-height:1.35; white-space:pre;">
# MAGIC <code>
# MAGIC <!-------------------ADD SOLUTION CODE BELOW------------------->
# MAGIC -- Test the product documentation search
# MAGIC SELECT
# MAGIC   product_name,
# MAGIC   LEFT(doc_content, 200) as doc_preview
# MAGIC FROM search_product_docs('bluetooth headphone connection');
# MAGIC <!-------------------END SOLUTION CODE------------------->
# MAGIC </code></pre>
# MAGIC
# MAGIC <script>
# MAGIC function copyBlockA22() {
# MAGIC   const el = document.getElementById("copy-block-a22");
# MAGIC   if (!el) return;
# MAGIC   const text = el.innerText;
# MAGIC   if (navigator.clipboard && navigator.clipboard.writeText) {
# MAGIC     navigator.clipboard.writeText(text)
# MAGIC       .then(() => alert("Copied to clipboard"))
# MAGIC       .catch(err => { console.error("Clipboard write failed:", err); fallbackCopyA22(text); });
# MAGIC   } else { fallbackCopyA22(text); }
# MAGIC }
# MAGIC function fallbackCopyA22(text) {
# MAGIC   const textarea = document.createElement("textarea");
# MAGIC   textarea.value = text;
# MAGIC   textarea.style.position = "fixed";
# MAGIC   textarea.style.left = "-9999px";
# MAGIC   document.body.appendChild(textarea);
# MAGIC   textarea.select();
# MAGIC   try { document.execCommand("copy"); alert("Copied to clipboard"); }
# MAGIC   catch (err) { console.error("Fallback copy failed:", err); alert("Could not copy to clipboard. Please copy manually."); }
# MAGIC   finally { document.body.removeChild(textarea); }
# MAGIC }
# MAGIC </script>
# MAGIC </details>

# COMMAND ----------

# MAGIC %md
# MAGIC ## B. Enabling Tooling in AI Playground
# MAGIC
# MAGIC Now that your tools are defined and validated, the next step is to connect them to an agent in the AI Playground. The Playground provides an interactive environment where you can attach Unity Catalog functions as tools, test agent behavior with live prompts, and compare responses across different models — all before writing any deployment code.

# COMMAND ----------

# MAGIC %md
# MAGIC ### B1. Open the AI Playground
# MAGIC
# MAGIC 1. In the Databricks workspace, navigate to **Playground** via the left-hand navigation pane under **AI/ML**.
# MAGIC 2. Select an LLM model — be sure it has the **"Tools enabled"** label to allow tool activation. For example, select **GPT-5.4**.Note the tool icon next to the model selection.

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC ### B2. Add Tools to Your Agent
# MAGIC
# MAGIC After selecting your model, you can now add tools in the Playground. Here is an image for reference:
# MAGIC
# MAGIC <img src="../../Includes/images/tool-select.png" alt="Tool Selection" width="600"/>
# MAGIC
# MAGIC 1. In the **Tools** menu, select **Add**.
# MAGIC 2. Select **+ Add tool**.
# MAGIC 3. Under the **UC Function** tab, click the dropdown menu labeled **Add hosted function**.
# MAGIC     - Select `labuserXX_XXX.default.search_product_docs` and click **Save**.
# MAGIC     - Repeat for your other function: `labuserXX_XXX.default.get_customer_interactions`.
# MAGIC
# MAGIC <div style="border-left: 4px solid #f44336; background: #ffebee; padding: 16px 20px; border-radius: 4px; margin: 16px 0;">
# MAGIC <div style="display: flex; align-items: flex-start; gap: 12px;">
# MAGIC <div>
# MAGIC <strong style="color: #c62828; font-size: 1.1em;">Warning</strong>
# MAGIC <p style="margin: 8px 0 0 0; color: #333;">Do not use <code>labuserXX_XXX.default.*</code> for this setup. Add each function individually.</p>
# MAGIC </div>
# MAGIC </div>
# MAGIC </div>

# COMMAND ----------

# MAGIC %md
# MAGIC ### B3. Test the Functions in the Playground
# MAGIC
# MAGIC With your tools attached, test the agent using prompts that require it to call one or more of your functions.
# MAGIC
# MAGIC 1. In the chat window, type a prompt that would require the agent to use one or more of your tools. Example prompts:
# MAGIC     - _"Show me the latest customer return."_
# MAGIC     - _"I want to return the product I purchased recently."_
# MAGIC 2. The agent doesn't know your account, so it will ask for your email. Provide `nicolas.pelaez@example.com` as an example. When asked about the product, use `bluetooth headphone` — it should return the right order.
# MAGIC 3. Follow the conversation and see if you are eligible for a return or not.
# MAGIC 4. **Review the Output** — Check the agent's response and verify that the output matches the expected results from your functions.

# COMMAND ----------

# MAGIC %md
# MAGIC ### B4. Compare Model Responses (Optional)
# MAGIC
# MAGIC You can add multiple endpoints or models to the Playground to compare how different LLMs use your tools. This is a useful way to evaluate which model best fits your use case before committing to a deployment configuration.

# COMMAND ----------

# MAGIC %md
# MAGIC ### B5. Export Your Agent (Optional)
# MAGIC
# MAGIC After testing, you can export your agent setup to a Python notebook for further development or deployment.
# MAGIC
# MAGIC 1. Navigate to **Get code** at the top of the AI Playground.
# MAGIC 2. Select **Create Agent Notebook**.
# MAGIC 3. This will open a new window showing pre-generated Python code.
# MAGIC     - Selecting **Create Agent Notebook** creates a new directory in your user workspace at **Workspace/Users/labuserXX_XXX/Agent databricks_<model_name><date_and_time>**, for example, **Agent databricks-gpt-5-4 2026-03-23 17:06:23**.
# MAGIC 4. Inspect the notebook and read the description of what it accomplishes. It is very similar to the `driver` notebook referenced in the accompanying demo, but our notebook has been specially configured for this lab environment.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Conclusion
# MAGIC
# MAGIC You have now completed the process of building, testing, and registering agent tools in Databricks. Key takeaways from this lab include:
# MAGIC
# MAGIC 1. **Structured tools** built as Unity Catalog SQL functions give agents typed, queryable access to Delta table data.
# MAGIC 2. **Unstructured tools** using the `vector_search()` TVF enable agents to retrieve semantically relevant documentation at query time.
# MAGIC 3. **Testing tools in SQL** before connecting them to an agent ensures correctness and reduces debugging time in the Playground.
# MAGIC 4. **The AI Playground** provides a low-friction environment for attaching UC functions as tools, testing prompts, and comparing model behavior.
# MAGIC 5. **Exporting an agent notebook** from the Playground gives you a ready-made starting point for production development and deployment.
# MAGIC
# MAGIC ### Next Steps
# MAGIC
# MAGIC In the next notebook, you will take these tools further by integrating them into a fully authored agent using MLflow's `ResponsesAgent`, evaluating its performance with Agent Evaluation, and registering it to Unity Catalog for governance and deployment.

# COMMAND ----------

# MAGIC %md
# MAGIC &copy; 2026 Databricks, Inc. All rights reserved. Apache, Apache Spark, Spark, the Spark Logo, Apache Iceberg, Iceberg, and the Apache Iceberg logo are trademarks of the <a href="https://www.apache.org/" target="_blank">Apache Software Foundation</a>.<br/><br/><a href="https://databricks.com/privacy-policy" target="_blank">Privacy Policy</a> | <a href="https://databricks.com/terms-of-use" target="_blank">Terms of Use</a> | <a href="https://help.databricks.com/" target="_blank">Support</a>