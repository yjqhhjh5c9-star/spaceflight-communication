%% 01_leo_downlink: LEO 下行链路端到端仿真 (MATLAB 版)
%  链条：轨道几何（距离/仰角/多普勒）→ 链路预算 → BPSK 理论误码率
%  依赖：Python + PyYAML（yaml_bridge 中转），无需 MATLAB Toolbox
%  用法：
%    cd projects/01_leo_downlink
%    run

clear; clc;

[script_dir, ~, ~] = fileparts(mfilename('fullpath'));
project_root = fullfile(script_dir, '..', '..');
addpath(fullfile(project_root, 'matlab', 'utils'));

out_dir = fullfile(script_dir, 'results');
if ~exist(out_dir, 'dir'), mkdir(out_dir); end

config = read_config(fullfile(script_dir, 'config.yaml'));

%% 常量 (SI)
mu = 3.986004418e14;
Re = 6371000;
omega_e = 7.2921159e-5;
c = 2.99792458e8;
kB = 1.380649e-23;

%% 轨道参数
h_km = config.orbit.altitude_km;
r = Re + h_km * 1000;
n = sqrt(mu / r^3);
T = 2 * pi / n;
incl = deg2rad(config.orbit.inclination_deg);
raan = deg2rad(config.orbit.raan_deg);
M0 = deg2rad(config.orbit.mean_anomaly_deg);
gmst0 = deg2rad(config.orbit.gmst0_deg);
dt = config.orbit.time_step_s;

%% 地面站
lat = deg2rad(config.ground_station.latitude_deg);
lon = deg2rad(config.ground_station.longitude_deg);
stn = [Re * cos(lat) * cos(lon); Re * cos(lat) * sin(lon); Re * sin(lat)];
stn_vel = [-omega_e * stn(2); omega_e * stn(1); 0];
min_el = config.ground_station.min_elevation_deg;

%% 时间网格（过顶时刻在 t=0 附近）
t = -T / 2 : dt : T / 2;
nu = M0 + n * t;
theta = gmst0 + omega_e * t;

%% 卫星 ECI 位置/速度，转 ECEF
ci = cos(incl); si = sin(incl);
co = cos(raan); so = sin(raan);
cn = cos(nu);   sn = sin(nu);

pos_eci = r * [co .* cn - so .* sn .* ci;
               so .* cn + co .* sn .* ci;
               sn .* si];
vel_eci = n * r * [-co .* sn - so .* cn .* ci;
                   -so .* sn + co .* cn .* ci;
                   cn .* si];

pos_ecef = [pos_eci(1,:) .* cos(theta) + pos_eci(2,:) .* sin(theta);
            -pos_eci(1,:) .* sin(theta) + pos_eci(2,:) .* cos(theta);
            pos_eci(3,:)];
stn_eci = [stn(1) .* cos(theta) + stn(2) .* sin(theta);
           -stn(1) .* sin(theta) + stn(2) .* cos(theta);
           stn(3) * ones(size(theta))];

%% 几何：距离 / 仰角 / 多普勒
los_ecef = pos_ecef - stn;
dist = sqrt(sum(los_ecef .^ 2, 1));
e = -sin(lon) * los_ecef(1,:) + cos(lon) * los_ecef(2,:);
north = -sin(lat) * cos(lon) * los_ecef(1,:) - sin(lat) * sin(lon) * los_ecef(2,:) + cos(lat) * los_ecef(3,:);
u = cos(lat) * cos(lon) * los_ecef(1,:) + cos(lat) * sin(lon) * los_ecef(2,:) + sin(lat) * los_ecef(3,:);
el = rad2deg(atan2(u, sqrt(e .^ 2 + north .^ 2)));

los_eci = pos_eci - stn_eci;
rel_vel = vel_eci - stn_vel;
vr = sum(rel_vel .* los_eci, 1) ./ dist;
freq = config.link_budget.frequency_hz;
doppler = vr / (c / freq);

%% 链路预算
fspl = 20 * log10(4 * pi * dist .* freq / c);
pr = config.link_budget.tx_power_dbm + config.link_budget.tx_gain_dbi ...
   + config.link_budget.rx_gain_dbi - fspl - config.link_budget.system_loss_db;
n0 = 10 * log10(kB * config.link_budget.noise_temperature_k * 1000);
cn0 = pr - n0;
eb_n0_link = cn0 - 10 * log10(config.link_budget.data_rate_bps);

%% 可见窗口
mask = el >= min_el;
if any(mask)
    idx = find(mask);
    t_start = t(idx(1));
    t_end = t(idx(end));
    pass_min = (t_end - t_start) / 60;
else
    t_start = NaN; t_end = NaN; pass_min = NaN;
end
[el_max, imax] = max(el);

%% 图 1：仰角曲线
fig1 = figure('Visible', 'off');
plot(t / 60, el, 'LineWidth', 1.5); hold on;
yline(min_el, 'r--', 'LineWidth', 1);
if any(mask)
    area(t(mask) / 60, el(mask), 'FaceAlpha', 0.15, 'EdgeColor', 'none');
end
plot(t(imax) / 60, el_max, 'ko');
text(t(imax) / 60 + 3, el_max, sprintf('max %.1f deg', el_max));
xlabel('Time since closest approach (min)');
ylabel('Elevation (deg)');
title('LEO satellite pass elevation profile');
grid on;
saveas(fig1, fullfile(out_dir, 'elevation_vs_time.png'));
close(fig1);

%% 图 2：C/N0 与多普勒
fig2 = figure('Visible', 'off');
subplot(2,1,1);
plot(t / 60, cn0, 'LineWidth', 1.5); grid on;
ylabel('C/N0 (dB Hz)'); title('Link quality over the pass');
subplot(2,1,2);
plot(t / 60, doppler / 1e3, 'LineWidth', 1.5); grid on;
xlabel('Time since closest approach (min)');
ylabel('Doppler shift (kHz)');
saveas(fig2, fullfile(out_dir, 'link_budget_vs_time.png'));
close(fig2);

%% 图 3：BPSK 理论 BER（AWGN）
eb_n0_range = config.channel.snr_db_range;
eb_n0_lin = 10 .^ (eb_n0_range / 10);
ber_theory = 0.5 * erfc(sqrt(eb_n0_lin));

fig3 = figure('Visible', 'off');
semilogy(eb_n0_range, ber_theory, 'o-', 'LineWidth', 1.5);
xlabel('Eb/N0 (dB)'); ylabel('BER'); title('BPSK BER over AWGN channel');
grid on;
saveas(fig3, fullfile(out_dir, 'ber_curve.png'));
close(fig3);

%% 摘要写入 results/summary.json
summary = struct( ...
    'experiment', config.simulation.name, ...
    'orbit', struct('altitude_km', h_km, 'inclination_deg', config.orbit.inclination_deg, ...
                    'period_min', round(T / 60, 2)), ...
    'geometry', struct('max_elevation_deg', round(el_max, 2), ...
                       'min_distance_km', round(min(dist) / 1000, 2), ...
                       'pass_start_s', round(t_start, 1), ...
                       'pass_end_s', round(t_end, 1), ...
                       'pass_duration_min', round(pass_min, 2), ...
                       'max_doppler_khz', round(max(abs(doppler)) / 1e3, 2)), ...
    'link_at_max_elevation', struct('fspl_db', round(fspl(imax), 2), ...
                                    'rx_power_dbm', round(pr(imax), 2), ...
                                    'cn0_db_hz', round(cn0(imax), 2), ...
                                    'eb_n0_db', round(eb_n0_link(imax), 2)));
fid = fopen(fullfile(out_dir, 'summary.json'), 'w', 'n', 'UTF-8');
fprintf(fid, '%s', jsonencode(summary));
fclose(fid);

%% 控制台摘要
fprintf('Experiment : %s\n', summary.experiment);
fprintf('Orbit      : %.0f km, incl %.0f deg, period %.2f min\n', h_km, config.orbit.inclination_deg, summary.orbit.period_min);
fprintf('Pass       : max elev %.1f deg, min dist %.1f km, duration %.2f min\n', ...
        summary.geometry.max_elevation_deg, summary.geometry.min_distance_km, summary.geometry.pass_duration_min);
fprintf('Max doppler: %.2f kHz\n', summary.geometry.max_doppler_khz);
fprintf('Link (max el): FSPL %.1f dB, Pr %.1f dBm, C/N0 %.1f dBHz, Eb/N0 %.1f dB\n', ...
        summary.link_at_max_elevation.fspl_db, summary.link_at_max_elevation.rx_power_dbm, ...
        summary.link_at_max_elevation.cn0_db_hz, summary.link_at_max_elevation.eb_n0_db);
fprintf('Outputs    : %s\n', out_dir);
