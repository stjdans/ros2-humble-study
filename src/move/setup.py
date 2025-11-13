from setuptools import find_packages, setup

package_name = 'move'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='ssm',
    maintainer_email='ssm@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'circle_node=move.circle_node:main',
            'triangle_node=move.triangle_node:main',
            'rectangle_node=move.rectangle_node:main',
            'scan_log=move.scan_log:main',
            'log_telop=move.log_telop:main',
            'log_telop_pyinput=move.log_telop_pyinput:main',
        ],
    },
)
