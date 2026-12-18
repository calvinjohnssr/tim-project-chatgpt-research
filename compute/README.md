# Azure compute worker (phase 1)
Status: repository-side prototype; Azure deployment not yet verified.
The worker polls a single JSON job every five minutes and writes verified results to this repository only. It does not execute arbitrary commands or downloaded code. Use a new job ID for changed inputs; do not overwrite pending jobs. Only D2 background is supported initially. No full CLASS/CAMB calculations yet.

## Deployment
Confirm Azure free-tier eligibility, VM, disk, network charges and quota in the Azure portal before provisioning. Use Ubuntu, SSH key authentication, and a non-root service account. Do not register a public-repository self-hosted Actions runner. No inbound worker port is needed.
Download worker.py from a reviewed fixed commit and inspect it before running. Use Python 3. Create a fine-grained GitHub token scoped only to this repository, Contents read/write and Metadata read-only, with expiry. Store it in a private environment file on the VM (mode 600), never in GitHub source, chat, shell command history or logs.
Run worker.py with TIM_GITHUB_TOKEN set securely; configure a systemd service with Restart=on-failure, User set to the dedicated unprivileged account, EnvironmentFile pointing to that private file, and NoNewPrivileges=true. Verify compute/results/d2-background-001.json and inspect service logs. Keep code updates manual and reviewed. Rotate credentials and stop/deallocate resources when not needed; storage may continue billing.
