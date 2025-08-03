{{- define "helm-repo.name" -}}
helm-repo
{{- end -}}

{{- define "helm-repo.fullname" -}}
{{ .Release.Name }}-helm-repo
{{- end -}}
