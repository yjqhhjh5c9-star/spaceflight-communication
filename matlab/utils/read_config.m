function config = read_config(config_path)
    %READ_CONFIG 加载 YAML 配置到 MATLAB struct
    %
    %   用法:
    %     config = read_config('experiments/configs/xxx.yaml');
    %     disp(config.simulation.name);
    %
    %   依赖:
    %     - Python 3.10+ (系统已安装)
    %     - PyYAML (conda 环境中)
    %     - yaml_bridge.py (同目录下的 YAML→JSON 桥接)
    %
    %   原理: MATLAB 原生不支持 YAML（需要 add-on），
    %   这里通过 JSON 中转 — Python 读 YAML 写 JSON，MATLAB 读 JSON。

    % 定位 yaml_bridge.py
    [script_dir, ~, ~] = fileparts(mfilename('fullpath'));
    bridge_script = fullfile(script_dir, 'yaml_bridge.py');

    if ~isfile(bridge_script)
        error('找不到 yaml_bridge.py: %s', bridge_script);
    end

    % 临时 JSON 路径
    json_path = [tempname, '.json'];

    % 调用 Python 桥接: YAML → JSON
    cmd = sprintf('python "%s" "%s" "%s"', bridge_script, config_path, json_path);
    [status, result] = system(cmd);

    if status ~= 0
        % 如果失败，可能在 Windows 下，尝试用 python3
        cmd = sprintf('python3 "%s" "%s" "%s"', bridge_script, config_path, json_path);
        [status, result] = system(cmd);
    end

    if status ~= 0
        error('YAML→JSON 转换失败。确认 Python + PyYAML 可用。\n系统输出:\n%s', result);
    end

    % MATLAB 原生 JSON 解析
    fid = fopen(json_path, 'r');
    raw = fread(fid, inf, 'uint8=>char')';
    fclose(fid);
    config = jsondecode(raw);

    % 清理临时文件
    delete(json_path);
end
