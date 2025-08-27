from setuptools import setup, find_packages

setup(
    name="nfl2025-matchups",
    version="0.1.0",
    description="NFL 2025 season weekly matchups package",
    author="Your Name",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    include_package_data=True,
    package_data={
        "nfl2025_matchups": ["data/schedule_2025.csv"],
    },
    install_requires=["pandas"],
)
