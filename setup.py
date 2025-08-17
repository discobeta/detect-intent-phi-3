from setuptools import setup, find_packages

setup(
    name="local-intent-agent",
    version="0.1.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "ollama>=0.3.3",
        "langchain>=0.3.5",
        "langchain-community>=0.3.5",
        "pydantic>=2.10.1",
        "sqlalchemy>=2.0.31",
        "rich>=13.7.1",
        "click>=8.1.7",
        "python-dotenv>=1.0.1",
        "aiosqlite>=0.20.0",
    ],
    extras_require={
        "dev": [
            "pytest>=8.3.3",
            "pytest-asyncio>=0.24.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "intent-agent=cli.main:main",
        ],
    },
    python_requires=">=3.8",
    author="Local Intent Agent",
    description="A local conversational agent with intent detection and slot filling",
)