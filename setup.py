from setuptools import setup, find_packages

setup(
    name="ai-web-testing-tool",
    version="1.0.0",
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        line.strip() for line in open('requirements.txt') 
        if line.strip() and not line.startswith('#')
    ],
    entry_points={
        'console_scripts': [
            'ai-tester=main:main',
        ],
    },
    python_requires='>=3.8',
    author="Your Name",
    author_email="your.email@example.com",
    description="AI-Powered Web Testing Tool",
    long_description=open('README.md').read(),
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/ai-web-testing-tool",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
)
