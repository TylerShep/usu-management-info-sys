import os
import requests
import pandas as pd
from requests.auth import HTTPBasicAuth


# JIRA CREDENTIALS, STORED
main_jira_domain = os.environ["JIRA_DOMAIN_PRIMARY"]
main_username = os.environ["JIRA_USERNAME_PRIMARY"]
main_api_token = os.environ["JIRA_API_TOKEN_PRIMARY"]
alt_jira_domain = os.environ["JIRA_DOMAIN_SECONDARY"]
alt_username = os.environ["JIRA_USERNAME_SECONDARY"]
alt_api_token = os.environ["JIRA_API_TOKEN_SECONDARY"]


class JiraIssuesService:
  
  # FUNCTION TO GET API URL BASED ON DOMAIN USED
  def JiraIssuesDomainApiUrl (domain):
    jira_issues_url = f'https://{domain}.atlassian.net/rest/api/3/search'
    
    return jira_issues_url

  # FUNCITON FOR ISSUES API GET REQUEST/RESPONSE
  def GetJiraIssues (username, api_token, domain, url):
    auth = HTTPBasicAuth(username, api_token)
    headers = {
      "Accept": "application/json"
    }
    query = {
      # 'jql': f'project = {rd_project_key}',  # Adjust this as needed for specific JQL query
      'fields': 'key, status, issuetype, project, created, updated, priority'
    }
    response = requests.request(
      "GET",
      jira_issues_url,
      headers=headers,
      auth=auth,
      params=query
    )
  
    return response

  # FUNCTION FOR REPONSE TRANSFORMATIONS
  def JiraDataTransformations (data):
    issues = pd.json_normalize(data['issues'])
    select_issues_fields = issues[["key", "fields.status.name", "fields.issuetype.name", "fields.priority.name", "fields.project.name", "fields.created", "fields.updated"]]
    # jira_issues = pd.to_datetime(select_issues[["fields.created", "fields.updated"]], utc=False).dt.tz_localize(None)
  
    return select_issues_fields

  # MAIN FUNCTION TO GET DATA IN DATAFRAME
  def GetIssues (username, api_token, domain):
    api_url = JiraIssuesDomainApiUrl(domain)
    response = GetJiraIssues(username, api_token, domain, api_url)

    if response.status_code == 200:
      data = response.json()
      jira_issues = JiraDataTransformations(data)
    
      return jira_issues

    else:
      break

    print(f'Failed Response, Error Code: {response.status_code}')


  issues_data = GetIssues(main_username, main_api_token, main_jira_domain)
  print(issues_data)
