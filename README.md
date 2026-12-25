# Multimodal AI Inference, Deployment, and Monitoring

We developed an Image-Text to Text interactive chatbot using Hugging Face. The chatbot takes user input of an image and a query about the image and responds back with an answer to the query. Past queries and responses are stored and provided to the model as a system instruction. This allows the user to ask follow-up questions about the same image.

## Application Demo

In this example, the user uploads an image of a car, asks the chatbot to describe it, and then asks about the history of the car.

![VLM Chat describing a blue Nissan Skyline and answering a follow-up question about its history](media/demo.gif)

## Development Stages

We developed four versions of VLM Chat for CS 553, Machine Learning Development and Operations, at Worcester Polytechnic Institute. Each directory contains the application as it was implemented for that case study.

| Stage | What we implemented | Technologies |
| --- | --- | --- |
| [01 — Multimodal Inference](01-inference/) | Local and API-based inference with conversation history | Streamlit, Transformers, Hugging Face Spaces, SQLite |
| [02 — Automated Deployment](02-deployment/) | Separate frontend and backend VMs with automatic server recovery | FastAPI, Uvicorn, Bash, cron |
| [03 — Containerization and Monitoring](03-monitoring/) | Application, container, and host monitoring | Docker Compose, Prometheus, Grafana |
| [04 — Cloud Deployment](04-cloud/) | Cloud deployments and an automated deployment pipeline for AWS | GitHub Actions, AWS, Azure, GCP |

## 01 — Multimodal Inference

This chatbot uses two different models from Hugging Face. We used [Gemma 3 4B](https://huggingface.co/google/gemma-3-4b-it) for running the model locally and [Gemma 3 27B](https://huggingface.co/google/gemma-3-27b-it) for running the model through Hugging Face Inference. The user can choose between the two from the Streamlit sidebar.

We hosted the chatbot on Hugging Face Spaces. In addition, we included a database for logging. The database stores the current query, response from the model, whether the model was run locally or through the API, and the chat history passed to the model.

## 02 — Automated Deployment

We deployed the Streamlit frontend and FastAPI backend on separate virtual machines. The frontend Streamlit app makes a POST request to the API based on user input and model selection. For this stage, we switched the local model to [SmolVLM 500M](https://huggingface.co/HuggingFaceTB/SmolVLM-500M-Instruct).

We used Bash scripts to copy the application files onto each VM, set up the Conda environments, and start the services. Every 30 minutes, a cron job ran [check_health.sh](02-deployment/check_health.sh). If the backend health check failed, the script called [deploy_app.sh](02-deployment/deploy_app.sh) to redeploy the application.

## 03 — Containerization and Monitoring

We created separate Docker images for the frontend and backend and used Docker Compose to run the containers on the same network. The backend runs SmolVLM locally and uses Gemma 4 31B for API-based inference.

![Streamlit sends requests to FastAPI, which runs local or hosted inference and logs the exchange. Prometheus collects metrics for Grafana.](media/architecture.png)

For the Python monitoring, we created two separate endpoints for Prometheus to scrape, one for the frontend and one for the backend. We tracked the number of requests, errors, and response times separately for each model. Since the default buckets for the histogram only go up to 10 seconds, we used custom bucket sizes to better represent our metrics.

Prometheus scrapes the metrics every 15 seconds. We also used cAdvisor to monitor the containers and Node Exporter to monitor the host machine.

## 04 — Cloud Deployment

For this stage, the Streamlit app calls the hosted model directly. We deployed the container on Amazon ECS Express Mode, Azure Container Apps, and Google Cloud Run.

![GitHub Actions builds and publishes the Docker image to Amazon ECR, deploys it to ECS, and checks the service status. Streamlit calls the Hugging Face API directly.](media/aws-deployment.png)

We configured a [GitHub Actions workflow](04-cloud/.github/workflows/deploy.yml) to automate the AWS deployment. The workflow uses OpenID Connect to authenticate with AWS, builds the Docker image, and pushes it to Amazon Elastic Container Registry. It then deploys the image to ECS Express Mode and checks the status of the service.

## Running the Project

The first stage contains the standalone Streamlit application, which allows the user to run the model locally or through the Hugging Face Inference API.

### Setup

Using Python 3.13, run the following commands from the repository root.

```bash
cd 01-inference
python -m pip install -r requirements.txt
```

Create a `.env` file in the `01-inference` directory containing a Hugging Face token with access to the required models.

```env
HF_TOKEN=your_hugging_face_token
```

### Run the application

```bash
python -m streamlit run src/streamlit_app.py
```

Open [http://localhost:8501](http://localhost:8501) and upload an image. The user can select between local and API-based inference using the sidebar.

### Run tests

```bash
python -m unittest discover -s tests -v
```

### Deployment and monitoring

Stages 2–4 contain the deployment scripts, Docker configurations, monitoring dashboards, and CI/CD workflows developed throughout the project. However, the original virtual machines, ngrok, and cloud deployments have been decommissioned.

## Limitations

The chatbot handles one image at a time. Response times depend on the hardware used for local inference and the availability of the hosted model. The original VM, tunnel, and cloud deployments have been decommissioned.

## Authors and Contributions

[Ishaan Patel](https://github.com/irpatel0) · [Sai Teja Sunku](https://github.com/SaiTeja6304)

- **Ishaan Patel** implemented the Gemma responses and chat history, automated server recovery, containerized the backend, implemented metric logging and visualization with Grafana & Prometheus, and configured the AWS deployment workflow.
- **Sai Teja Sunku** worked on the Streamlit frontend, VM setup, frontend container, Docker Compose configuration, Ngrok tunnel setup, and deployments to Azure and Google Cloud.

**Original repositories**

 [Case Study 1](https://github.com/SaiTeja6304/CS553-Case-Study-1) · [Case Study 2](https://github.com/SaiTeja6304/CS553-Case-Study-2) · [Case Study 3](https://github.com/SaiTeja6304/CS553-Case-Study-3) · [Case Study 4](https://github.com/SaiTeja6304/CS553-Case-Study-4)
