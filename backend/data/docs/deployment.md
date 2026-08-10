# Deployment

The service is containerized with Docker and deployed to Google Cloud
Run. Cloud Build runs the continuous integration pipeline: build the
image, push it to Artifact Registry, and deploy the new revision.
Infrastructure is defined in Terraform so the cloud setup is
reproducible and version controlled. To deploy the service to the cloud,
run the Cloud Build pipeline or apply the Terraform configuration.
