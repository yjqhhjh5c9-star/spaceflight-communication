%% 实验入口脚本模板
% 用法:
%   cd projects/01_xxx/
%   run                    % 在 MATLAB 中运行
%
% 或命令行:
%   matlab -batch "cd projects/01_xxx; run"

clear; clc;

% 定位项目根目录（从本文件位置向上两级）
[script_dir, ~, ~] = fileparts(mfilename('fullpath'));
project_root = fullfile(script_dir, '..', '..');

% 读取配置
config_path = fullfile(script_dir, 'config.yaml');
config = read_config(config_path);

fprintf('实验: %s\n', config.simulation.name);
fprintf('配置加载成功\n');

% TODO: 在此填入 MATLAB 实验逻辑
% 1. 数据生成或加载
% 2. 仿真计算
% 3. 结果保存到 results/

%% 完成后
fprintf('实验完成。\n');
