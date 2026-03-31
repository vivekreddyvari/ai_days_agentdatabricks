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
# MAGIC # Demo - From AI Playground to Deployment
# MAGIC
# MAGIC ## Overview
# MAGIC
# MAGIC In this demo, you will learn how to move from rapid prototyping in the AI Playground to a fully deployed agent in Databricks. Starting with an exported Playground notebook, you'll build an agent that can call Unity Catalog functions and vector search endpoints, test its responses, evaluate its performance with MLflow's GenAI Evaluation tools, and deploy it for production use. This process demonstrates the full lifecycle of an AI agent—from experimentation to deployment—showing how Databricks unifies tool creation, testing, evaluation, and deployment into a single streamlined workflow.
# MAGIC
# MAGIC ## Learning Objectives
# MAGIC
# MAGIC By the end of this demonstration, you will be able to:
# MAGIC
# MAGIC 1. **Inspect Unity Catalog and workspace assets** that power agent tooling
# MAGIC 2. **Understand and modify** a Playground-exported agent notebook
# MAGIC 3. **Build a tool-calling agent** with MLflow's `ResponsesAgent`
# MAGIC 4. **Manually test and evaluate** the agent using MLflow Trace UI and Agent Evaluation
# MAGIC 5. **Log and register the agent** to Unity Catalog for governance and reproducibility
# MAGIC
# MAGIC <div style="border-left: 4px solid #f44336; background: #ffebee; padding: 16px 20px; border-radius: 4px; margin: 16px 0;">
# MAGIC <div style="display: flex; align-items: flex-start; gap: 12px;">
# MAGIC <div>
# MAGIC <strong style="color: #c62828; font-size: 1.1em;">Prerequisites</strong>
# MAGIC <p style="margin: 8px 0 0 0; color: #333;">Complete <strong>Build Agent Tools and Prototype with AI Playground</strong> before proceeding. This will help you understand the various UC and workspace assets that were created as part of the workspace setup.</p>
# MAGIC </div>
# MAGIC </div>
# MAGIC </div>

# COMMAND ----------

# MAGIC %md
# MAGIC ## Demo Scenario
# MAGIC
# MAGIC You are building an intelligent customer service agent for an e-commerce company. The agent needs to handle customer inquiries about returns, refunds, and product support. To make the agent effective, you'll use specialized tools that can:
# MAGIC
# MAGIC - Access customer service data to retrieve recent return requests
# MAGIC - Look up company policies to ensure compliance with business rules
# MAGIC - Review customer order history to determine eligibility for returns
# MAGIC - Search product documentation to provide technical support
# MAGIC
# MAGIC This scenario demonstrates how to combine structured data queries with unstructured document search to create a comprehensive customer service solution using Unity Catalog functions as agent tools.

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

# COMMAND ----------

# MAGIC %run "../../Includes/Classroom-Setup-3.1"

# COMMAND ----------

# MAGIC %md
# MAGIC ## A. Inspecting UC & Workspace Assets

# COMMAND ----------

# MAGIC %md
# MAGIC ### A1. Unity Catalog Assets
# MAGIC
# MAGIC As part of the setup for this demonstration and Workspace, multiple Unity Catalog functions have been created.
# MAGIC
# MAGIC - You can inspect your catalog's functions by clicking on **Catalog** in the left menu and navigating to your `user catalog` > `default`. 
# MAGIC
# MAGIC Here is a summary of the four SQL functions available:
# MAGIC
# MAGIC | Function | Description |
# MAGIC |---|---|
# MAGIC | `get_latest_return` | Returns the most recent customer service interaction, such as returns |
# MAGIC | `get_service_history` | Takes a `user_name` as input and returns the number of returns and the issue category |
# MAGIC | `get_return_policy` | Returns the details of the Return Policy |
# MAGIC | `search_product_docs` | Searches product documentation using vector search to retrieve relevant excerpts for troubleshooting and support |
# MAGIC
# MAGIC You can also view these in the UI by opening **Catalog** in a new window and navigating to `labuserXX_XXX.default` to inspect the metadata of each function.

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC ### A2. Workspace Assets
# MAGIC
# MAGIC In addition to UC functions, two workspace-level resources have been provisioned as part of this classroom setup:
# MAGIC
# MAGIC - A **standard vector search endpoint** has been provisioned. You have access to query this endpoint, but you do not have the ability to see the indexed table due to limitations with the lab environment.
# MAGIC - An **agent pre-deployed to a model serving endpoint** is available. We will recreate the agent later in the course, but due to time constraints, we will be querying this pre-deployed agent for this demo.
# MAGIC
# MAGIC <div style="border-left: 4px solid #1976d2; background: #e3f2fd; padding: 16px 20px; border-radius: 4px; margin: 16px 0;">
# MAGIC <div style="display: flex; align-items: flex-start; gap: 12px;">
# MAGIC <div>
# MAGIC <strong style="color: #0d47a1; font-size: 1.1em;">Further Learning</strong>
# MAGIC <ul style="margin: 12px 0 0 16px; color: #333;">
# MAGIC <li>This course does not go into detail on deploying a vector search endpoint. See our <a href="https://www.databricks.com/training/catalog?search=generative+ai+solution+development" style="color: #1976d2; text-decoration: underline;">other course offerings</a> on this topic.</li>
# MAGIC <li>This course does not go into detail on deploying agents as apps on Databricks. See the <a href="https://docs.databricks.com/aws/en/machine-learning/model-serving/" style="color: #1976d2; text-decoration: underline;">official documentation</a> and the course <a href="https://www.databricks.com/training/catalog/generative-ai-application-deployment-and-monitoring-2713" style="color: #1976d2; text-decoration: underline;">Generative AI Application Deployment and Monitoring</a> for more information.</li>
# MAGIC </ul>
# MAGIC </div>
# MAGIC </div>
# MAGIC </div>

# COMMAND ----------

# MAGIC %md
# MAGIC ## B. Inspecting and Understanding the Contents of an Agent Notebook from Playground

# COMMAND ----------

# MAGIC %md
# MAGIC ### B1. Overview of the Exported Agent Notebook
# MAGIC
# MAGIC After enabling an agent to use tools from Unity Catalog (see [Section D]($../M02 - Building AI Agents on Databricks/2.2 - Build Agent Tools and Prototype with AI Playground); full instructions are also provided in the Appendix), you can export a notebook to begin customizing and tuning your agent. Before doing so, let's walk through a sample notebook that illustrates a typical starting point for development.
# MAGIC
# MAGIC As part of the lab setup, there is a **[driver notebook]($./Agent Files/driver)** that has been exported from the Playground. This notebook builds a tool-calling agent on Databricks using MLflow's `ResponsesAgent` and shows the full lifecycle:
# MAGIC
# MAGIC 1. Author an agent that can call tools (Unity Catalog functions, optional Vector Search retrievers) via an OpenAI-compatible endpoint hosted by Databricks.
# MAGIC 2. Manually test the agent (predict + streaming).
# MAGIC 3. Evaluate the agent with MLflow GenAI Evaluation scorers.
# MAGIC 4. Log the agent to MLflow with required workspace resources.
# MAGIC 5. Register to Unity Catalog.
# MAGIC 6. Deploy the agent with `databricks.agents` (skipped due to time constraints for this course).

# COMMAND ----------

# MAGIC %md
# MAGIC ### B2. Running the Driver Notebook
# MAGIC
# MAGIC Follow the steps below to open and run the exported agent notebook.
# MAGIC
# MAGIC 1. Navigate to the folder called **Agent Files** using the folder icon in the left sidebar menu. It is located in the same folder as this notebook, or click **[here]($./Agent Files/driver)**.
# MAGIC 2. In that folder you will find two files:
# MAGIC     - `driver`: A notebook that closely resembles the notebook exported from Playground, specially configured for this lab environment.
# MAGIC     - `env.json`: This file is blank until you run the `driver` notebook, after which it will contain your personal labuser catalog.
# MAGIC 3. Open the `driver` notebook and click the **Run all** button at the top right.
# MAGIC     - This notebook walks through how to use the tools you built with your agent from the Playground. Specifically, it will:
# MAGIC         - Author a tool-calling [MLflow `ResponsesAgent`](https://mlflow.org/docs/latest/api_reference/python_api/mlflow.pyfunc.html#mlflow.pyfunc.ResponsesAgent) that uses the OpenAI client
# MAGIC         - Manually test the agent's output
# MAGIC         - Evaluate the agent with [Agent Evaluation](https://www.databricks.com/product/machine-learning/retrieval-augmented-generation)
# MAGIC         - Log and deploy the agent
# MAGIC
# MAGIC **NOTE:** Once you run this notebook, you will find an additional `.py` file called `agent.py`. This is created by the `driver` notebook.

# COMMAND ----------

# MAGIC %md
# MAGIC ## C. Agent Evaluation, MLflow, and Your UC-Registered Agent

# COMMAND ----------

# MAGIC %md
# MAGIC ### C1. Reviewing Evaluation Output in MLflow
# MAGIC
# MAGIC After successfully running the `driver` notebook, let's view the evaluation output. Use the table of contents icon on the left side menu and navigate to **Evaluate the agent with Agent Evaluation**.
# MAGIC
# MAGIC **NOTE:** This course does _not_ perform a deep dive on MLflow. See the course [Agent Evaluation on Databricks](https://www.databricks.com/training/catalog/agent-evaluation-on-databricks-2668?itm_source=www&itm_category=training&itm_page=catalog&itm_location=body&itm_component=general-asset-card&itm_offer=agent-evaluation-on-databricks-2668) for further training on this topic.
# MAGIC
# MAGIC Follow these steps to investigate the output for **cell 15**:
# MAGIC
# MAGIC 1. As part of the output, there will be a blue button that says **View evaluation results in MLflow**. Click on it. This will open a new window within Databricks showing the evaluation results within MLflow.
# MAGIC
# MAGIC 2. Click on one of the queries shown in the logs section and navigate to the **Details & Timeline** tab. This will show the trace breakdown, input/output prompts, attributes, events, and assessments as part of the evaluation process. Notice that the assessment shows the rationale behind the feedback assessment. The screenshot below shows a typical output.
# MAGIC
# MAGIC ![MLflow Evaluation Results](../../Includes/images/mosaic-ai-framework.png)
# MAGIC
# MAGIC 3. Click on one of the completions and take a look at some of the thoughts being used in the chat tab. For example, in the screenshot below we see that in the first completion, the assistant chose to search for relevant product documentation.
# MAGIC
# MAGIC ![MLflow Completion Detail](../../Includes/images/mosaic-ai-framework2.png)
# MAGIC
# MAGIC 4. This notebook also performs a pre-deployment validation step with sample input data in **cell 17**, which is best practice before registering to Unity Catalog.
# MAGIC
# MAGIC 5. Your agent model has been registered to Unity Catalog at `labuserXX_XXX.default.my_first_agent`. Navigate there using the **Catalog** menu to confirm the model was registered as part of running **cell 19**.

# COMMAND ----------

# MAGIC %md
# MAGIC ### C2. Querying an Agent Deployed to Model Serving
# MAGIC
# MAGIC The `driver` notebook stops short of deploying the model. A pre-deployed model is already available for you to query.
# MAGIC
# MAGIC 1. Navigate to **Serving** on the left side menu and click on the model called `agents_dbacademy-datasets-demo-agent-model`.
# MAGIC 2. Click on **Use** at the top right.
# MAGIC 3. Begin querying! Here are some example prompts:
# MAGIC     - _Get the order history of @ronald54@example.net_
# MAGIC     - _Can you tell me the policy for exchanging items?_

# COMMAND ----------

# MAGIC %md
# MAGIC ## D. Exporting Your Own Agent Notebook

# COMMAND ----------

# MAGIC %md
# MAGIC ### D1. Export from AI Playground
# MAGIC
# MAGIC Once you have enabled an agent to use tools from UC (see the Appendix for a refresher), you can export a notebook and begin developing in your own environment using it as a template.
# MAGIC
# MAGIC 1. After selecting all the tools from `labuserXX_XXX.default` for your model in the **Playground**, navigate to **Get code** at the top.
# MAGIC 2. Select **Create Agent Notebook**.
# MAGIC 3. This will open a new window showing you pre-generated Python code.
# MAGIC     - Selecting **Create Agent Notebook** creates a new directory in your user notebook with path **Workspace/Users/labuserXX_XXX/Agent databricks_<model_name><date_and_time>**, for example, **Agent databricks-gpt-5-4 2026-03-23 17:06:23**.
# MAGIC 4. Inspect the notebook and read the description of what it accomplishes. It is very similar to our `driver` notebook mentioned above, but our notebook has been specially configured for this lab environment.

# COMMAND ----------

# MAGIC %md
# MAGIC ## E. Conclusion
# MAGIC
# MAGIC In this demonstration, you completed the journey from Playground experimentation to agent deployment. Key takeaways include:
# MAGIC
# MAGIC 1. **Unity Catalog functions** serve as the tool layer for your agent, providing structured and unstructured data retrieval capabilities.
# MAGIC 2. **Playground-exported notebooks** provide a ready-made starting point for authoring, testing, and evaluating agents using MLflow's `ResponsesAgent`.
# MAGIC 3. **MLflow GenAI Evaluation** enables you to measure agent quality through scorers, traces, and assessment rationales before deployment.
# MAGIC 4. **Pre-deployment validation** with sample inputs is a best practice before registering a model to Unity Catalog.
# MAGIC 5. **Registering the agent** to Unity Catalog ensures governance, reproducibility, and discoverability across your organization.
# MAGIC
# MAGIC ### Next Steps
# MAGIC
# MAGIC In the next notebook, you will explore more advanced agent patterns, including multi-turn conversation handling and custom evaluation scorers to further refine agent quality before production deployment.

# COMMAND ----------

# MAGIC %md
# MAGIC # Appendix
# MAGIC
# MAGIC For completeness, the steps below describe how to enable tooling in the AI Playground.

# COMMAND ----------

# MAGIC %md
# MAGIC ## F. Enabling Tooling in AI Playground

# COMMAND ----------

# MAGIC %md
# MAGIC ### F1. Open the AI Playground
# MAGIC
# MAGIC 1. In the Databricks workspace, navigate to **Playground** via the left-hand navigation pane under **AI/ML**.
# MAGIC 2. Select a foundation model — be sure it has the **"Tools enabled"** label to allow tool activation. For example, select **GPT-5.4**. Note the tool icon next to the model selection. If the tool is not enabled, pick a different model. 

# COMMAND ----------

# MAGIC %md
# MAGIC ### F2. Add Tools to Your Agent
# MAGIC
# MAGIC After selecting your model, you can now add tools in the Playground. Here is an image for reference:
# MAGIC
# MAGIC ![Tool Selection](../../Includes/images/tool-select.png)
# MAGIC
# MAGIC 1. In the **Tools** menu, select **Add**.
# MAGIC 2. Select **+ Add tool**.
# MAGIC 3. Under the **UC Function** tab, click the dropdown menu labeled **Add hosted function**.
# MAGIC     - Select `labuserXX_XXX.default.search_product_docs` and click **Save**.
# MAGIC     - Repeat for the other functions: `get_latest_return`, `get_service_history`, and `get_return_policy`.
# MAGIC     - **WARNING:** Do not use `labuserXX_XXX.default.*` for this setup.
# MAGIC 4. **Test the Functions** — In the chat window, type a prompt that would require the agent to use one or more of your tools. Example prompts:
# MAGIC     - _"Show me the latest customer return."_
# MAGIC     - _"I want to return the product I purchased recently."_
# MAGIC     - The agent doesn't know your account, so it will ask for your email. Provide `nicolas.pelaez@example.com` as an example. When asked about the product, use `bluetooth headphone` and it should return the right order.
# MAGIC     - Follow the conversation and see if you are eligible for a return or not.
# MAGIC 5. **Review the Output** — Check the agent's response and verify that the output matches the expected results from your functions.

# COMMAND ----------

# MAGIC %md
# MAGIC &copy; 2026 Databricks, Inc. All rights reserved. Apache, Apache Spark, Spark, the Spark Logo, Apache Iceberg, Iceberg, and the Apache Iceberg logo are trademarks of the <a href="https://www.apache.org/" target="_blank">Apache Software Foundation</a>.<br/><br/><a href="https://databricks.com/privacy-policy" target="_blank">Privacy Policy</a> | <a href="https://databricks.com/terms-of-use" target="_blank">Terms of Use</a> | <a href="https://help.databricks.com/" target="_blank">Support</a>