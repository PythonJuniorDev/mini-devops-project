# OpenShift Deployment Example

This folder contains example Kubernetes/OpenShift manifests for deploying the Mini DevOps Task Manager API.

## Files

- `deployment.yaml` – Defines the application deployment, container image, replica count and environment variables.
- `service.yaml` – Exposes the application internally within the OpenShift cluster.
- `route.yaml` – Defines external HTTPS access to the application through an OpenShift Route.

## Deployment Flow

1. OpenShift retrieves the Docker image from Docker Hub.
2. The Deployment manages the application Pod.
3. The Service provides internal network access.
4. The Route provides external HTTPS access.

## Container Image

`miriamdev/mini-devops-api:latest`

## Validation

The YAML syntax of all three manifests was checked locally using Python and PyYAML.

## Limitations

These manifests have not been deployed to a running OpenShift cluster. Their runtime behavior, networking and HTTPS configuration have therefore not been tested.

The SQLite database also requires persistent storage configuration for a production deployment.