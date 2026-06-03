from setuptools import setup, find_packages

setup(
    name="ai-commit-cli",
    version="1.0.0",
    description="AI-powered git commit message generator",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="Farizrmd",
    url="https://github.com/Farizrmd/ai-commit-cli",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=["click>=8.0"],
    entry_points={"console_scripts": ["ai-commit=ai_commit.cli:cli"]},
    classifiers=[
        "Development Status :: 4 - Beta",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Topic :: Software Development :: Version Control :: Git",
    ],
)
