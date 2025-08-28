import requests
import json
import zipfile
import base64
import os
import schedule
import time
from packaging import requirements
from tqdm import tqdm

# List of popular packages (normalized to lowercase as per PyPI convention)
POPULAR_PACKAGES = [
    'numpy', 'pandas', 'matplotlib', 'tensorflow', 'scikit-learn',
    'pytorch', 'requests', 'beautifulsoup4', 'django', 'flask',
    'fastapi', 'seaborn', 'scipy', 'keras', 'xgboost',
    'nltk', 'pillow', 'sqlalchemy', 'rich', 'pytest'
]

def fetch_latest_versions(package_name):
    """
    Fetch all available versions of a given package from PyPI.
    """
    url = f"https://pypi.org/pypi/{package_name}/json"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return list(response.json()['releases'].keys())
    except requests.RequestException as e:
        print(f"Failed to fetch versions for {package_name}: {e}")
        return []

def fetch_version_data(package_name, version):
    """
    Fetch metadata for a specific package version from PyPI and extract dependencies.
    """
    url = f"https://pypi.org/pypi/{package_name}/{version}/json"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()['info'].get('requires_dist', [])
    except requests.RequestException as e:
        print(f"Failed to fetch data for {package_name} {version}: {e}")
        return []

def prioritize_packages(knowledge_graph, popular_only=False):
    """
    Return a list of packages to update, prioritizing popular ones if specified.
    """
    if popular_only:
        return POPULAR_PACKAGES
    else:
        return list(knowledge_graph.keys())

def update_knowledge_graph(local_path, popular_only=False):
    """
    Load the knowledge graph, update with new versions and dependencies, and save back.
    """
    try:
        with open(local_path, 'r') as f:
            graph = json.load(f)
    except FileNotFoundError:
        graph = {}

    packages = prioritize_packages(graph, popular_only)
    
    # Initialize progress bar for packages
    print(f"Updating {'popular' if popular_only else 'all'} packages...")
    for package in tqdm(packages, desc="Processing packages", unit="package"):
        if package not in graph:
            graph[package] = {'versions': [], 'dependency_packages': {}}

        existing_versions = graph[package]['versions']
        latest_versions = fetch_latest_versions(package)
        new_versions = [v for v in latest_versions if v not in existing_versions]

        # Progress bar for new versions of the current package
        for version in tqdm(new_versions, desc=f"Versions for {package}", unit="version", leave=False):
            deps = fetch_version_data(package, version)
            # Parse dependencies safely
            parsed_deps = [str(requirements.Requirement(dep)) for dep in deps if dep]
            graph[package]['versions'].append(version)
            graph[package]['dependency_packages'][version] = parsed_deps

        # Sort versions for consistency
        graph[package]['versions'].sort(key=lambda v: tuple(map(int, v.split('.'))) if v.replace('.', '').isdigit() else v)

    with open(local_path, 'w') as f:
        json.dump(graph, f, indent=4)
    print("Knowledge graph updated and saved locally.")

def download_kgraph_from_github(repo_owner, repo_name, file_path, token):
    """
    Download KGraph.zip from a private GitHub repository using the API.
    """
    local_zip = 'KGraph.zip'
    api_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/contents/{file_path}"
    headers = {
        'Authorization': f'token {token}',
        'Accept': 'application/vnd.github.v3+json'
    }

    print("Downloading KGraph.zip from GitHub...")
    try:
        response = requests.get(api_url, headers=headers, timeout=10)
        response.raise_for_status()
        content = response.json()['content']
        # Decode base64 content
        zip_content = base64.b64decode(content)
        with open(local_zip, 'wb') as f:
            f.write(zip_content)
        print("KGraph.zip downloaded successfully.")
        return local_zip
    except requests.RequestException as e:
        print(f"Failed to download KGraph.zip: {e}")
        return None

def upload_kgraph_to_github(repo_owner, repo_name, file_path, local_zip, token, popular_only):
    """
    Upload the updated KGraph.zip to the GitHub repository.
    """
    api_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/contents/{file_path}"
    headers = {
        'Authorization': f'token {token}',
        'Accept': 'application/vnd.github.v3+json'
    }

    # Get current SHA for the file
    print("Fetching SHA for KGraph.zip...")
    try:
        response = requests.get(api_url, headers=headers, timeout=10)
        response.raise_for_status()
        sha = response.json()['sha']
    except requests.RequestException as e:
        print(f"Failed to get SHA: {e}")
        return False

    # Read and encode the zip file
    print("Encoding updated KGraph.zip...")
    try:
        with open(local_zip, 'rb') as f:
            content = f.read()
        b64_content = base64.b64encode(content).decode('utf-8')
    except Exception as e:
        print(f"Failed to read/encode zip file: {e}")
        return False

    # Prepare payload
    data = {
        'message': f"Automated {'daily' if popular_only else 'weekly'} update of KGraph.zip",
        'content': b64_content,
        'sha': sha
    }

    # Upload
    print("Uploading KGraph.zip to GitHub...")
    try:
        response = requests.put(api_url, headers=headers, json=data, timeout=10)
        response.raise_for_status()
        print("KGraph.zip uploaded successfully.")
        return True
    except requests.RequestException as e:
        print(f"Failed to upload KGraph.zip: {e} - {response.text if 'response' in locals() else ''}")
        return False

def main(popular_only=False):
    """
    Orchestrate the download, update, and upload process for a private GitHub repository.
    """
    local_json = 'KGraph.json'
    local_zip = 'KGraph.zip'
    repo_owner = 'SMTpip'
    repo_name = 'SMTpip_tool'
    file_path = 'KGraph.zip'

    # Get GitHub token
    token = os.environ.get('GITHUB_TOKEN')
    if not token:
        print("GITHUB_TOKEN environment variable not set.")
        return

    # Download KGraph.zip
    zip_path = download_kgraph_from_github(repo_owner, repo_name, file_path, token)
    if not zip_path:
        return

    # Extract the JSON
    print("Extracting KGraph.zip...")
    try:
        with zipfile.ZipFile(local_zip, 'r') as z:
            z.extractall('.')
        print("KGraph.zip extracted successfully.")
    except zipfile.BadZipFile as e:
        print(f"Failed to extract zip: {e}")
        os.remove(local_zip)
        return

    # Update the knowledge graph
    update_knowledge_graph(local_json, popular_only)

    # Zip the updated JSON
    print("Creating updated KGraph.zip...")
    try:
        with zipfile.ZipFile(local_zip, 'w', compression=zipfile.ZIP_DEFLATED) as z:
            z.write(local_json)
        print("KGraph.zip created successfully.")
    except Exception as e:
        print(f"Failed to create zip: {e}")
        if os.path.exists(local_json):
            os.remove(local_json)
        if os.path.exists(local_zip):
            os.remove(local_zip)
        return

    # Upload to GitHub
    upload_kgraph_to_github(repo_owner, repo_name, file_path, local_zip, token, popular_only)

    # Clean up local files
    print("Cleaning up local files...")
    if os.path.exists(local_json):
        os.remove(local_json)
    if os.path.exists(local_zip):
        os.remove(local_zip)
    print("Cleanup complete.")

# Scheduler setup
def daily_update():
    print(f"Starting daily update at {time.strftime('%Y-%m-%d %H:%M:%S')}")
    main(popular_only=True)
    print("Daily update completed.")

def weekly_update():
    print(f"Starting weekly update at {time.strftime('%Y-%m-%d %H:%M:%S')}")
    main(popular_only=False)
    print("Weekly update completed.")

schedule.every().day.at("00:00").do(daily_update)
schedule.every().sunday.at("01:00").do(weekly_update)

if __name__ == "__main__":
    print("Starting scheduler...")
    while True:
        schedule.run_pending()
        time.sleep(60)