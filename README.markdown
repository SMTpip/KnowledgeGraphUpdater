[![DOI](https://zenodo.org/badge/1046500518.svg)](https://doi.org/10.5281/zenodo.21944394)


# Knowledge Graph Updater for Python Packages

This project maintains an up-to-date knowledge graph of Python packages hosted on PyPI, stored as a compressed JSON file (`KGraph.zip`) in a private GitHub repository. The script automates the process of downloading the knowledge graph, updating it with the latest package versions and dependencies, and uploading it back to the repository. It supports daily updates for 20 popular packages and weekly updates for all packages in the graph.

## Features
- **Automated Updates**: Fetches package metadata from PyPI's JSON API to update versions and dependencies.
- **Prioritized Updates**: Daily updates for popular packages (e.g., `numpy`, `pandas`, `tensorflow`) and weekly updates for all packages (~8,000).
- **Private Repository Support**: Downloads and uploads `KGraph.zip` from/to a private GitHub repository using authenticated API calls.
- **Progress Tracking**: Displays progress bars for package and version processing using the `tqdm` library.
- **Centralized Storage**: Stores the knowledge graph as `KGraph.zip` in the GitHub repository `SMTpip/SMTpip_tool`.

## Prerequisites
- **Python 3.6+**: Ensure Python is installed (`python3 --version`).
- **GitHub Personal Access Token**: A token with `repo` scope for accessing and updating the private repository.
- **Git**: To clone the repository (optional, if you prefer to manage the code via Git).
- **Internet Connection**: For accessing PyPI and GitHub APIs.

## Setup Instructions

### 1. Clone the Repository (Optional)
If you have access to the private repository, clone it:
```bash
git clone https://github.com/SMTpip/SMTpip_tool.git
cd SMTpip_tool
```
Alternatively, download the script (`kgraph_updater.py`) and `requirements.txt` directly.

### 2. Create and Activate a Virtual Environment
To avoid conflicts with system-wide Python packages, use a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
```
On Windows, use:
```bash
python -m venv venv
venv\Scripts\activate
```

If the `venv` module is not available, install it:
```bash
sudo apt install python3-venv  # On Debian/Ubuntu
```

### 3. Install Dependencies
Install the required Python packages listed in `requirements.txt`:
```bash
pip install -r requirements.txt
```
The `requirements.txt` includes:
- `requests`: For making HTTP requests to PyPI and GitHub APIs.
- `schedule`: For scheduling daily and weekly updates.
- `packaging`: For parsing dependency strings.
- `tqdm`: For displaying progress bars.

### 4. Set Up GitHub Token
Create a GitHub personal access token with the `repo` scope:
1. Go to [GitHub Settings > Developer settings > Personal access tokens](https://github.com/settings/tokens).
2. Generate a new token with `repo` scope (for private repositories).
3. Set the token as an environment variable:
   ```bash
   export GITHUB_TOKEN=your_personal_access_token
   ```
   Add this to your `~/.bashrc` or `~/.zshrc` for persistence, or set it in the terminal session before running the script.

### 5. Ensure KGraph.zip Exists
The script expects a `KGraph.zip` file in the `SMTpip/SMTpip_tool` repository, containing `KGraph.json`. If it doesn't exist, create an initial `KGraph.json` (e.g., an empty JSON object `{}`), zip it, and upload it to the repository manually:
```bash
echo "{}" > KGraph.json
zip KGraph.zip KGraph.json
```
Then, use the GitHub web interface or API to upload `KGraph.zip` to `SMTpip/SMTpip_tool`.

## Running the Script
Run the script to start the scheduler:
```bash
python kgraph_updater.py
```
The script runs indefinitely, performing:
- **Daily Updates**: At 00:00 (midnight), updates the 20 popular packages (`numpy`, `pandas`, etc.).
- **Weekly Updates**: Every Sunday at 01:00, updates all packages in the knowledge graph.

To stop the script, press `Ctrl+C`.

## What to Expect
### Script Behavior
1. **Download**: Downloads `KGraph.zip` from the private repository using the GitHub API.
2. **Extract**: Unzips `KGraph.zip` to `KGraph.json`.
3. **Update**:
   - Fetches the latest versions and dependencies from PyPI for the selected packages (20 popular packages daily, all packages weekly).
   - Displays progress bars for processing packages and their versions.
   - Updates the knowledge graph with new versions and dependencies.
4. **Save and Zip**: Saves the updated `KGraph.json` and zips it into `KGraph.zip`.
5. **Upload**: Uploads the updated `KGraph.zip` to the GitHub repository, overwriting the previous version.
6. **Cleanup**: Removes temporary local files (`KGraph.json`, `KGraph.zip`).

### Sample Output
```
Starting scheduler...
Starting daily update at 2025-08-28 15:23:00
Downloading KGraph.zip from GitHub...
KGraph.zip downloaded successfully.
Extracting KGraph.zip...
KGraph.zip extracted successfully.
Updating popular packages...
Processing packages: 100%|█████████████████████| 20/20 [00:05<00:00,  4.00package/s]
Versions for numpy: 100%|█████████████████████| 2/2 [00:01<00:00,  2.00version/s]
Versions for pandas: 100%|████████████████████| 1/1 [00:00<00:00,  2.50version/s]
...
Knowledge graph updated and saved locally.
Creating updated KGraph.zip...
KGraph.zip created successfully.
Fetching SHA for KGraph.zip...
Encoding updated KGraph.zip...
Uploading KGraph.zip to GitHub...
KGraph.zip uploaded successfully.
Cleaning up local files...
Cleanup complete.
Daily update completed.
```

### Knowledge Graph Structure
The `KGraph.json` file has the following structure:
```json
{
  "package_name": {
    "versions": ["version1", "version2", ...],
    "dependency_packages": {
      "version1": ["dep1", "dep2", ...],
      "version2": ["dep3", "dep4", ...],
      ...
    }
  },
  ...
}
```

## Troubleshooting
- **Authentication Errors**: Ensure the `GITHUB_TOKEN` has the `repo` scope and the account has access to `SMTpip/SMTpip_tool`.
- **PyPI API Issues**: If PyPI requests fail, check your internet connection or add rate limiting (e.g., `time.sleep(0.5)` between requests).
- **GitHub API Rate Limits**: Authenticated requests allow 5,000 per hour. Monitor usage for weekly updates (~8,000 packages).
- **File Not Found**: Ensure `KGraph.zip` exists in the repository and contains a valid `KGraph.json`.
- **Permission Denied**: Verify write permissions in the directory where the script runs.

## Potential Enhancements
- **Logging**: Add logging to a file for tracking errors and successes.
- **Rate Limiting**: Implement delays or the `ratelimit` library to handle PyPI and GitHub API limits.
- **Parallel Processing**: Use `concurrent.futures` for faster API calls.
- **Dependency Validation**: Verify dependencies exist on PyPI.
- **Backup**: Store incremental backups of `KGraph.zip` with timestamps.

## License
This project is licensed under the MIT License (or specify your preferred license).
