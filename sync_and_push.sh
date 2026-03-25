#!/bin/bash

# Sync from BYU class repo and push to personal repo

# Pull latest from class repo
git fetch origin
git merge origin/main

# Check for merge conflicts
if [ $? -ne 0 ]; then
    echo "Merge conflicts detected! Resolve them, then run:"
    echo "  git add ."
    echo "  git commit -m 'your message'"
    echo "  git push myorigin main"
    exit 1
fi

# Stage, commit, and push to personal repo
git add .
read -p "Commit message: " msg
git commit -m "$msg"
git push myorigin main

echo "Done! Synced from BYU repo and pushed to your repo."
