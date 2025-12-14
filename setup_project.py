import os
import sys
import subprocess
from pathlib import Path

def run_command(command):
    """Run a shell command and return output"""
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        return result.returncode, result.stdout, result.stderr
    except Exception as e:
        return 1, "", str(e)

def main():
    print("=" * 60)
    print("Sweet Shop Management System - Setup Script")
    print("=" * 60)
    
    project_root = Path(__file__).parent
    
    # Step 1: Check Python version
    print("\n1. Checking Python version...")
    returncode, stdout, stderr = run_command("python --version")
    if returncode == 0:
        print(f"✓ Python found: {stdout.strip()}")
    else:
        print("✗ Python not found. Please install Python 3.8+")
        return
    
    # Step 2: Create virtual environment
    print("\n2. Creating virtual environment...")
    venv_path = project_root / "venv"
    if not venv_path.exists():
        returncode, stdout, stderr = run_command("python -m venv venv")
        if returncode == 0:
            print("✓ Virtual environment created")
        else:
            print("✗ Failed to create virtual environment")
            print(stderr)
            return
    else:
        print("✓ Virtual environment already exists")
    
    # Step 3: Activate virtual environment and install packages
    print("\n3. Installing dependencies...")
    
    # For Windows
    if os.name == 'nt':
        pip_path = project_root / "venv" / "Scripts" / "pip.exe"
        python_path = project_root / "venv" / "Scripts" / "python.exe"
        
        # Install requirements
        returncode, stdout, stderr = run_command(f'"{pip_path}" install -r requirements.txt')
    else:
        # For Linux/Mac
        pip_path = project_root / "venv" / "bin" / "pip"
        python_path = project_root / "venv" / "bin" / "python"
        
        returncode, stdout, stderr = run_command(f'"{pip_path}" install -r requirements.txt')
    
    if returncode == 0:
        print("✓ Dependencies installed successfully")
    else:
        print("✗ Failed to install dependencies")
        print(stderr)
        return
    
    # Step 4: Check PostgreSQL
    print("\n4. Checking PostgreSQL...")
    print("Note: Please ensure PostgreSQL is installed and running")
    print("Default connection: postgresql://postgres:postgres@localhost:5432/sweetshop")
    
    # Step 5: Run migrations
    print("\n5. Running database migrations...")
    returncode, stdout, stderr = run_command(f'"{python_path}" manage.py migrate')
    if returncode == 0:
        print("✓ Database migrations completed")
    else:
        print("✗ Failed to run migrations")
        print(stderr)
        return
    
    # Step 6: Create superuser
    print("\n6. Creating superuser (admin)...")
    print("You can create a superuser later with: python manage.py createsuperuser")
    
    # Step 7: Collect static files
    print("\n7. Collecting static files...")
    returncode, stdout, stderr = run_command(f'"{python_path}" manage.py collectstatic --noinput')
    if returncode == 0:
        print("✓ Static files collected")
    else:
        print("✗ Failed to collect static files")
        print(stderr)
    
    # Step 8: Summary
    print("\n" + "=" * 60)
    print("SETUP COMPLETE!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Start the development server:")
    print("   python manage.py runserver")
    print("\n2. Access the application:")
    print("   - Main site: http://localhost:8000")
    print("   - Admin panel: http://localhost:8000/admin/")
    print("\n3. Create initial data:")
    print("   python create_test_data.py")
    print("\nTo run the server:")
    print(f"   {python_path} manage.py runserver")
    print("\n" + "=" * 60)

if __name__ == "__main__":
    main()