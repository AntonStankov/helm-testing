#!/usr/bin/env python3
"""
Script to add Helm charts to Nexus Repository Manager
Uses the raw repository API to upload packaged Helm charts (.tgz files)
"""

import os
import sys
import argparse
import requests
import glob
from pathlib import Path
from urllib.parse import urlparse, urljoin
import base64


class NexusHelmUploader:
    def __init__(self, nexus_url, username, password, repository_name="helm-repo"):
        self.nexus_url = nexus_url.rstrip('/')
        self.username = username
        self.password = password
        self.repository_name = repository_name
        self.repo_url = f"{self.nexus_url}/repository/{repository_name}/"
        
        # Create session with authentication
        self.session = requests.Session()
        self.session.auth = (username, password)
        
        # Set headers
        self.session.headers.update({
            'User-Agent': 'nexus-helm-uploader/1.0'
        })

    def verify_connection(self):
        """Verify connection to Nexus and repository exists"""
        try:
            response = self.session.get(self.repo_url)
            if response.status_code == 200:
                print(f"Successfully connected to Nexus repository: {self.repository_name}")
                return True
            elif response.status_code == 401:
                print(f"Authentication failed. Check username/password.")
                return False
            elif response.status_code == 404:
                print(f"Repository '{self.repository_name}' not found.")
                print(f"   Make sure the repository exists in Nexus at: {self.nexus_url}")
                return False
            else:
                print(f"Unexpected response: {response.status_code} - {response.text}")
                return False
        except requests.exceptions.RequestException as e:
            print(f"Connection error: {e}")
            return False

    def upload_chart(self, chart_path):
        """Upload a single Helm chart (.tgz file) to Nexus"""
        chart_path = Path(chart_path)
        
        if not chart_path.exists():
            print(f"File not found: {chart_path}")
            return False
            
        if not chart_path.suffix == '.tgz':
            print(f"File must be a .tgz file: {chart_path}")
            return False
            
        print(f"Uploading {chart_path.name} to {self.repository_name}...")
        
        try:
            with open(chart_path, 'rb') as f:
                # Upload to the root of the repository
                upload_url = urljoin(self.repo_url, chart_path.name)
                
                response = self.session.put(
                    upload_url,
                    data=f,
                    headers={'Content-Type': 'application/gzip'}
                )
                
                if response.status_code in [200, 201]:
                    print(f"Successfully uploaded {chart_path.name}")
                    return True
                else:
                    print(f"Upload failed: {response.status_code} - {response.text}")
                    return False
                    
        except Exception as e:
            print(f"Error uploading {chart_path.name}: {e}")
            return False

    def upload_charts_from_directory(self, directory):
        """Upload all .tgz files from a directory"""
        directory = Path(directory)
        
        if not directory.exists():
            print(f"Directory not found: {directory}")
            return False
            
        chart_files = list(directory.glob("*.tgz"))
        
        if not chart_files:
            print(f"No .tgz files found in {directory}")
            return False
            
        print(f"Found {len(chart_files)} chart(s) in {directory}")
        
        success_count = 0
        for chart_file in chart_files:
            if self.upload_chart(chart_file):
                success_count += 1
                
        print(f"\nUpload Summary: {success_count}/{len(chart_files)} charts uploaded successfully")
        return success_count == len(chart_files)

    def list_repository_contents(self):
        """List contents of the Helm repository"""
        try:
            response = self.session.get(self.repo_url)
            if response.status_code == 200:
                print(f"\nRepository '{self.repository_name}' contents:")
                # Note: This is basic - Nexus raw repos don't provide directory listings
                # You might need to use the Search API for better listing
                print("   (Use Nexus web UI to view repository contents)")
                return True
            else:
                print(f"Failed to list repository contents: {response.status_code}")
                return False
        except Exception as e:
            print(f"Error listing repository: {e}")
            return False


def main():
    parser = argparse.ArgumentParser(
        description="Upload Helm charts to Nexus Repository Manager",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Upload a single chart
  python add-helm-chart-to-repo.py -f my-chart-1.0.0.tgz
  
  # Upload all charts from a directory
  python add-helm-chart-to-repo.py -d /path/to/charts/
  
  # Use custom Nexus URL and repository
  python add-helm-chart-to-repo.py -f chart.tgz -u http://nexus.example.com:8081 -r my-helm-repo
  
  # Use environment variables for credentials
  export NEXUS_USERNAME=admin
  export NEXUS_PASSWORD=secret
  python add-helm-chart-to-repo.py -f chart.tgz
        """
    )
    
    parser.add_argument('-f', '--file', 
                       help='Path to Helm chart .tgz file to upload')
    parser.add_argument('-d', '--directory', 
                       help='Directory containing .tgz files to upload')
    parser.add_argument('-u', '--url', 
                       default='http://localhost:8081',
                       help='Nexus base URL (default: http://localhost:8081)')
    parser.add_argument('-r', '--repository', 
                       default='helm-repo',
                       help='Nexus repository name (default: helm-repo)')
    parser.add_argument('--username', 
                       default=os.getenv('NEXUS_USERNAME', 'admin'),
                       help='Nexus username (default: admin, or NEXUS_USERNAME env var)')
    parser.add_argument('--password', 
                       default=os.getenv('NEXUS_PASSWORD', 'admin123'),
                       help='Nexus password (default: admin123, or NEXUS_PASSWORD env var)')
    parser.add_argument('--list', action='store_true',
                       help='List repository contents after upload')
    parser.add_argument('--dry-run', action='store_true',
                       help='Show what would be uploaded without actually uploading')

    args = parser.parse_args()

    # Validate arguments
    if not args.file and not args.directory:
        print("Error: Must specify either --file or --directory")
        parser.print_help()
        sys.exit(1)

    if args.file and args.directory:
        print("Error: Cannot specify both --file and --directory")
        sys.exit(1)

    # Create uploader instance
    uploader = NexusHelmUploader(
        nexus_url=args.url,
        username=args.username,
        password=args.password,
        repository_name=args.repository
    )

    print(f"   Nexus Helm Chart Uploader")
    print(f"   Nexus URL: {args.url}")
    print(f"   Repository: {args.repository}")
    print(f"   Username: {args.username}")
    print()

    # Verify connection
    if not uploader.verify_connection():
        sys.exit(1)

    if args.dry_run:
        print("DRY RUN MODE - No files will be uploaded")
        if args.file:
            print(f"   Would upload: {args.file}")
        elif args.directory:
            directory = Path(args.directory)
            chart_files = list(directory.glob("*.tgz"))
            print(f"   Would upload {len(chart_files)} chart(s) from {directory}")
            for chart in chart_files:
                print(f"     - {chart.name}")
        sys.exit(0)

    # Upload charts
    success = False
    if args.file:
        success = uploader.upload_chart(args.file)
    elif args.directory:
        success = uploader.upload_charts_from_directory(args.directory)

    # List repository contents if requested
    if args.list:
        uploader.list_repository_contents()

    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()