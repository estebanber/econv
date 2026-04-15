"""
Setup script for econv.
"""

from setuptools import setup, find_packages
import os

# Read version from package
with open(os.path.join('econv', '__init__.py'), 'r') as f:
    for line in f:
        if line.startswith('__version__'):
            version = line.split('=')[1].strip().strip('"').strip("'")
            break
    else:
        version = '0.1.0'

setup(
    name='econv',
    version=version,
    description='A CLI tool for unit conversions (numbers, timestamps, encodings)',
    long_description=open('README.md', 'r').read(),
    long_description_content_type='text/markdown',
    author='eberna',
    packages=find_packages(),
    python_requires='>=3.7',
    entry_points={
        'console_scripts': [
            'econv=econv.cli:main',
        ],
    },
    classifiers=[
        'Development Status :: 3 - Alpha',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Topic :: Utilities',
    ],
    keywords='cli conversion unit hex binary base64 timestamp',
)