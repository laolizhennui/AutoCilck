import PyInstaller.__main__

PyInstaller.__main__.run([
    'main.py',
    '--onefile',  # 打包成单个exe文件
    '--windowed',  # 不显示命令行窗口（GUI程序）
    '--name=AutoClicker',  # 输出文件名
    '--add-binary=click.dll;.',  # 添加click.dll（二进制文件）
    '--clean',  # 清理缓存

])