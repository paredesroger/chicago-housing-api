# Chicago Housing Price Prediction API

A containerized REST API that serves a machine learning model for predicting housing prices in the Chicago market.

## Approach

Using a baseline XGBoost model to focus on the deployment and serving infrastructure. The goal was to build a reliable, easily deployable inference service.

Key technical details:
* Data Validation: Used Pydantic to enforce input schemas and handle validation errors.
* API Framework: Built with FastAPI, utilizing lifespan context managers for model loading and resource management.
* Containerization: Packaged in a Docker container with an optimized layer build, running as a non-root user.
* Testing: Included a pytest suite covering both successful inferences and invalid data handling.

## Tech Stack
* API: FastAPI, Uvicorn
* Model: XGBoost, Scikit-Learn
* Validation: Pydantic
* Testing: Pytest, HTTPX
* Infrastructure: Docker, GitHub Actions, Terraform (AWS)

## How to Run Locally

1. Build the image:
   docker build -t chicago-housing-api:latest .

2. Run the container:
   docker run -p 8000:8000 chicago-housing-api:latest

3. Test the API:
   Navigate to http://127.0.0.1:8000/docs in your browser to interact with the Swagger UI and test the /predict endpoint.

## Cloud Deployment (AWS)

Because the application is stateless and containerized, it is ready for cloud deployment. The included `infrastructure/main.tf` outlines a target AWS architecture:

* **CI/CD:** GitHub Actions to run tests. This can be extended to push the built image to Amazon ECR.
* **Compute:** The container can be deployed via AWS App Runner for a managed service, or Amazon ECS with Fargate for a microservice architecture.
* **Health Checks:** The `/health` endpoint is exposed specifically for load balancer integration.

### V2 Architecture: Decoupled MLOps

To support rapid model iterations without requiring a full software deployment, the V2 architecture decouples the model artifact from the container image. The container dynamically loads the latest model version from an S3 registry at startup via FastAPI's lifespan events.


```mermaid
graph BT
    %% Data Scientist Workflow
    subgraph DS [Data Scientist Workspace]
        DSTrain[1. Model Training & Iteration]
        DSSave[2. Save Artifact]
    end

    %% Storage Layer
    subgraph ArtifactStorage [Artifact Store]
        S3Model[AWS S3: Model Registry]
        S3Model -- "Versioned Artifacts" --> DSSave
    end

    %% CI/CD & Image Workflow
    subgraph CICDPipeline [Automated Pipeline]
        GACode[3. Git Push]
        GATest[4. Run Pytest]
        GABuild[5. Docker Build]
        GAPush[6. Push Image]

        GACode --> GATest
        GATest --> GABuild
        GABuild --> GAPush
    end

    %% Container Registry
    subgraph Registry [Container Registry]
        ECR[Amazon ECR]
        GAPush --> ECR
    end

    %% Client/User Flow
    Client[7. User/Client POST /predict]

    %% Compute/Inference Layer
    subgraph AWS_VPC [AWS ECS / App Runner]
        ALB[8. Load Balancer]
        
        subgraph ScalingGroup [Auto-Scaling Group]
            Task1[9. FastAPI Container 1]
            Task2[FastAPI Container 2]
        end

        Client --> ALB
        ALB -- "Stateless Routing" --> Task1
        ALB --> Task2
    end

    %% Decoupled Model Loading Flow
    Task1 -- "Fetch Model on Startup" --> S3Model
    Task2 --> S3Model

    %% Monitoring & Observability
    subgraph Observability [Observability & MLOps]
        CloudWatchMetrics[10a. System Metrics]
        S3InferenceLog[10b. Inference Logging]

        ScalingGroup -- "Latency/CPU" --> CloudWatchMetrics
        ScalingGroup -- "Async Input/Prediction Data" --> S3InferenceLog
    end
```