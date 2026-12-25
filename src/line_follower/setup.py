from setuptools import setup
from glob import glob
name = 'line_follower'
setup(name=name, version='0.1.0', packages=[name],
      data_files=[('share/ament_index/resource_index/packages', ['resource/' + name]),
                  ('share/' + name, ['package.xml']),
                  ('share/' + name + '/launch', glob('launch/*.launch.py')),
                  ('share/' + name + '/config', glob('config/*'))],
      install_requires=['setuptools'], zip_safe=True,
      maintainer='Project Maintainer', maintainer_email='maintainer@example.com',
      description='ROS 2 line following simulation', license='MIT',
      entry_points={'console_scripts': ['simulator = line_follower.simulator:main',
                                       'controller = line_follower.controller:main']})
