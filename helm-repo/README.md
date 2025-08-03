<h1> Usage of the HELM REPOSITORY</h1>

Here is how we add new chart to the repository if its bare docker container: ```docker cp mychart-0.1.0.tgz <container_id>:/usr/share/nginx/html/charts/```

Here is how we regenerate the main ```index.yaml``` file: ```docker exec -u root <container_id> helm repo index /usr/share/nginx/html/charts --url http://<your-host>/charts```