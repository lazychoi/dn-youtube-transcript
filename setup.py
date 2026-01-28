from setuptools import setup

setup(
    name='dn-youtube-transcript',
    version='1.0.0',
    py_modules=['dnYoutubeScript'],
    install_requires=[
        'youtube-transcript-api',
        'requests',
        'tqdm',
    ],
    entry_points={
        'console_scripts': [
            'dn-ytt=dnYoutubeScript:main',
        ],
    },
    author='Jun L Choi',
    description='CLI tool to download YouTube transcripts',
    python_requires='>=3.7',
)