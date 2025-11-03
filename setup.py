from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="dupclean",
    version="1.0.0",
    author="opencode",
    author_email="",
    description="Cross-platform duplicate file finder and cleaner",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/dupclean",
    packages=find_packages(),
    py_modules=["dupclean"],
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.6",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.6",
    entry_points={
        "console_scripts": [
            "dupclean=dupclean:main",
        ],
    },
)