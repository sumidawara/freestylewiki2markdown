#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FreeStyleWiki to Markdown converter
"""

import re
import os
from pathlib import Path


class FreeStyleWikiToMarkdown:
    def __init__(self):
        self.in_list = False
        self.in_blockquote = False
        
    def convert_line(self, line: str) -> str:
        """Convert a single line from FreeStyleWiki to Markdown"""
        
        # コメント欄は除外
        if line.startswith('{{') and line.endswith('}}'):
            return ''
        
        # 見出し変換
        # !!! → #
        # !! → ##
        # ! → ###
        if line.startswith('!!!'):
            return '# ' + line[3:].strip()
        elif line.startswith('!!'):
            return '## ' + line[2:].strip()
        elif line.startswith('!'):
            return '### ' + line[1:].strip()
        
        # リスト変換
        # * → -
        if line.startswith('*'):
            level = len(line) - len(line.lstrip('*'))
            indent = '  ' * (level - 1)
            content = line.lstrip('*').strip()
            return f'{indent}- {content}'
        
        # 定義リスト変換
        # :: → **term**
        # ::: → description (インデント)
        if line.startswith(':::'):
            content = line[3:].strip()
            return f'  {content}'
        elif line.startswith('::'):
            term = line[2:].strip()
            return f'\n**{term}**'
        
        # 引用変換（もし必要なら）
        # "" → >
        if line.startswith('""'):
            content = line[2:].strip()
            return f'> {content}'
        
        # 水平線
        if line.strip() == '----':
            return '---'
        
        # 通常の行
        return line
    
    def convert_content(self, content: str) -> str:
        """Convert entire content from FreeStyleWiki to Markdown"""
        
        lines = content.split('\n')
        converted_lines = []
        
        for line in lines:
            converted_line = self.convert_line(line)
            if converted_line is not None:  # None でない場合のみ追加
                converted_lines.append(converted_line)
        
        # 空行を適切に処理
        result = '\n'.join(converted_lines)
        
        # 連続する空行を1つにまとめる
        result = re.sub(r'\n{3,}', '\n\n', result)
        
        return result.strip()


def convert_file(input_path: Path, output_path: Path):
    """Convert a single FreeStyleWiki file to Markdown"""
    
    print(f'Converting: {input_path} -> {output_path}')
    
    # ファイルを読み込み
    with open(input_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 変換
    converter = FreeStyleWikiToMarkdown()
    markdown_content = converter.convert_content(content)
    
    # 出力ディレクトリを作成
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # ファイルを書き出し
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(markdown_content)
    
    print(f'✓ Converted successfully')


def convert_directory(input_dir: str, output_dir: str):
    """Convert all .wiki or .txt files in directory"""
    
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    
    print(f'Input directory: {input_path.absolute()}')
    print(f'Output directory: {output_path.absolute()}')
    print(f'Input directory exists: {input_path.exists()}')
    
    if not input_path.exists():
        print(f'Error: Input directory does not exist: {input_dir}')
        return
    
    # 変換対象のファイル拡張子
    extensions = ['.wiki', '.txt', '.md']  # .mdも追加
    
    # まずディレクトリ内のファイルをリストアップ
    all_files = list(input_path.rglob('*'))
    print(f'\nTotal files found: {len([f for f in all_files if f.is_file()])}')
    
    converted_count = 0
    
    # ディレクトリを走査
    for file_path in all_files:
        if file_path.is_file():
            print(f'  Found file: {file_path} (extension: {file_path.suffix})')
            
            if file_path.suffix in extensions:
                # 相対パスを取得
                relative_path = file_path.relative_to(input_path)
                
                # 出力ファイルパス（拡張子を.mdに変更）
                output_file = output_path / relative_path.with_suffix('.md')
                
                # 変換実行
                convert_file(file_path, output_file)
                converted_count += 1
    
    print(f'\nConversion complete!')
    print(f'Files converted: {converted_count}')
    print(f'Input:  {input_dir}')
    print(f'Output: {output_dir}')


if __name__ == '__main__':
    # ========================================
    # ここを編集してください
    # ========================================
    INPUT_DIR = '../markdown'   # 変換前ディレクトリ
    OUTPUT_DIR = '../markdown2'   # 変換後ディレクトリ
    # ========================================
    
    convert_directory(INPUT_DIR, OUTPUT_DIR)