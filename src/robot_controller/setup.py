from setuptools import find_packages, setup

package_name = 'robot_controller'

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
    maintainer='root',
    maintainer_email='root@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'robot_status = robot_controller.robot_status:main',
            'robot_monitor = robot_controller.robot_monitor:main',
            'robot_service = robot_controller.robot_service:main',
            'move_robot_server = robot_controller.move_robot_server:main',
            'move_robot_client = robot_controller.move_robot_client:main',
        ],
    },
)
