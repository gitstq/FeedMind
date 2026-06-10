from setuptools import setup, find_packages

setup(
    name="feedmind",
    version="1.0.0",
    author="gitstq",
    description="Lightweight AI-Powered RSS Intelligent Reading Engine | 轻量级AI驱动RSS智能阅读引擎",
    long_description=open("README.md", encoding="utf-8").read() if __import__('os').path.exists("README.md") else "",
    long_description_content_type="text/markdown",
    url="https://github.com/gitstq/FeedMind",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "feedparser>=6.0",
    ],
    extras_require={
        "web": ["flask>=3.0"],
        "tui": ["rich>=13.0"],
        "ai-openai": ["openai>=1.0"],
        "ai-anthropic": ["anthropic>=0.20"],
        "ai-local": ["requests>=2.31"],
        "all": ["flask>=3.0", "rich>=13.0", "openai>=1.0", "anthropic>=0.20", "requests>=2.31"],
    },
    entry_points={
        "console_scripts": [
            "feedmind=feedmind.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Environment :: Web Environment",
        "Intended Audience :: Developers",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Natural Language :: Chinese (Simplified)",
        "Natural Language :: English",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Internet :: WWW/HTTP",
        "Topic :: Communications",
        "Topic :: Utilities",
    ],
)
