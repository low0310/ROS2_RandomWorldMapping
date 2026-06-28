import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'my_explorer'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # This line is what copies launch files — is it there?
        (os.path.join('share', package_name, 'launch'),
            glob('launch/*.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='cslow',
    maintainer_email='cslow@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [ 
            'explorer = my_explorer.explorer_node:main', 
            'recorder = my_MonoSLAMDataRecorder.recorder_node:main'
        ],
    },
)
