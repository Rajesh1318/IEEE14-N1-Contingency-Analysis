clc
clear
define_constants;

% Load IEEE 14-bus system
mpc = loadcase('case14');

% Disable detailed output and Q-limit enforcement
opt = mpoption('verbose',0,'out.all',0,...
    'pf.enforce_q_lims',0);

% 15 transmission lines matching pandapower case14
lines = [
    1  2
    1  5
    2  3
    2  4
    2  5
    3  4
    4  5
    6  11
    6  12
    6  13
    9  10
    9  14
    10 11
    12 13
    13 14
    ];

n = size(lines,1);

% Initialize results
Loss_MW = nan(n,1);
Vmin = nan(n,1);
Vmax = nan(n,1);
Violations = nan(n,1);
Converged = false(n,1);

% N-1 contingency analysis
for i = 1:n

    temp = mpc;

    f = lines(i,1);
    t = lines(i,2);

    % Identify transmission line
    idx = find(...
        (temp.branch(:,F_BUS)==f & ...
        temp.branch(:,T_BUS)==t) | ...
        (temp.branch(:,F_BUS)==t & ...
        temp.branch(:,T_BUS)==f));

    assert(numel(idx)==1,'Check branch mapping');

    % Disconnect transmission line
    temp.branch(idx,BR_STATUS) = 0;

    % Run power flow
    r = runpf(temp,opt);

    Converged(i) = r.success;

    if r.success

        Loss_MW(i) = sum(r.branch(:,PF) ...
            + r.branch(:,PT));

        Vmin(i) = min(r.bus(:,VM));
        Vmax(i) = max(r.bus(:,VM));

        Violations(i) = sum(...
            r.bus(:,VM)<0.95 | ...
            r.bus(:,VM)>1.05);

    end
end

% Create results table
Results = table(lines(:,1),lines(:,2),...
    Converged,Loss_MW,Vmin,Vmax,Violations,...
    'VariableNames',{'FromBus','ToBus',...
    'Converged','Loss_MW','Vmin','Vmax',...
    'VoltageViolations'});

% Display results
disp(Results)

% Export CSV file
writetable(Results,'MATPOWER_N1_Results.csv');

fprintf('\nCompleted %d contingencies.\n',n);
fprintf('Converged cases: %d\n',sum(Converged));