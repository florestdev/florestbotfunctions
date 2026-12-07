from setuptools import setup, find_packages
import pathlib, sys

def get_libraries():
    return open(pathlib.Path(sys.argv[0]).parent.resolve() / "libraries.txt", 'r').readlines()

setup(name='florestbotfunctions', version='1.9.7', description='Уникальная библиотека Florest\'а', long_description='https://github.com/florestdev/florestbotfunctions', author='florestdev', author_email='hello@florest.dev', packages=find_packages(), python_requires='>=3.10', project_urls={"Social Resources": 'https://florest.dev', 'GitHub of Project':"https://github.com/florestdev/florestbotfunctions"}, install_requires=get_libraries())