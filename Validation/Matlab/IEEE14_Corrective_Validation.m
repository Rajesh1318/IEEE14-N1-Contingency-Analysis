clc
clear
define_constants;

mpc = loadcase('case14');

% PGLib ratings
ratings = [
    1  2  472
    1  5  128
    2  3  145
    2  4  158
    2  5  161
    3  4  160
    4  5  664
    4  7  141
    4  9  53
    5  6  117
    6  11 134
    6  12 104
    6  13 201
    7  8  167
    7  9  267
    9  10 325
    9  14 99
    10 11 141
    12 13 99
    13 14 76
];

% Match branch ratings
pairs = sort(mpc.branch(:,[F_BUS T_BUS]),2);

[matched,loc] = ismember(pairs,ratings(:,1:2),'rows');

assert(all(matched),'Rating mismatch');

rate = ratings(loc,3);

% Disconnect line 1-2
idx = find(ismember(pairs,[1 2],'rows'));

assert(numel(idx)==1);

mpc.branch(idx,BR_STATUS) = 0;

% Scenario names
Scenario = [
    "Redispatch"
    "Redispatch_Q_Limits"
    "Redispatch_Q_Voltage_Control"
];

% Initialize variables
Loss_MW = zeros(3,1);
MaxLoading = zeros(3,1);
Vmin = zeros(3,1);
Vmax = zeros(3,1);
Violations = zeros(3,1);
Overloads = zeros(3,1);
Slack_P = zeros(3,1);
Slack_Q = zeros(3,1);
P_Violations = zeros(3,1);
Q_Violations = zeros(3,1);

for i = 1:3

    temp = mpc;

    % Generator redispatch
    temp.gen(temp.gen(:,GEN_BUS)==2,PG) = 140;
    temp.gen(temp.gen(:,GEN_BUS)==3,PG) = 50;

    % Reactive power limit enforcement
    enforceQ = double(i >= 2);

    % Voltage control
    if i == 3

        buses = [1 6 8];

        temp.gen(ismember(temp.gen(:,GEN_BUS),...
            buses),VG) = 1.04;

        temp.bus(ismember(temp.bus(:,BUS_I),...
            buses),VM) = 1.04;

    end

    % Power flow settings
    opt = mpoption('verbose',0,...
                   'out.all',0,...
                   'pf.enforce_q_lims',enforceQ,...
                   'pf.nr.max_it',100);

    % Run power flow
    r = runpf(temp,opt);

    assert(r.success,'Power flow failed');

    % Active power losses
    Loss_MW(i) = sum(r.branch(:,PF) + ...
                     r.branch(:,PT));

    % Branch loading
    Sf = hypot(r.branch(:,PF),r.branch(:,QF));

    St = hypot(r.branch(:,PT),r.branch(:,QT));

    Loading = 100*max(Sf,St)./rate;

    MaxLoading(i) = max(Loading);

    Overloads(i) = sum(Loading > 100);

    % Voltage analysis
    V = r.bus(:,VM);

    Vmin(i) = min(V);
    Vmax(i) = max(V);

    Violations(i) = sum(V<0.95 | V>1.05);

    % Bus 1 generator output
    slack = r.gen(:,GEN_BUS)==1;

    Slack_P(i) = r.gen(slack,PG);
    Slack_Q(i) = r.gen(slack,QG);

    % Generator limit checks
    tol = 1e-6;

    P_Violations(i) = sum(...
        r.gen(:,PG)<r.gen(:,PMIN)-tol | ...
        r.gen(:,PG)>r.gen(:,PMAX)+tol);

    Q_Violations(i) = sum(...
        r.gen(:,QG)<r.gen(:,QMIN)-tol | ...
        r.gen(:,QG)>r.gen(:,QMAX)+tol);

end

% Create results table
Results = table(Scenario,Loss_MW,MaxLoading,...
    Vmin,Vmax,Violations,Overloads,...
    Slack_P,Slack_Q,P_Violations,Q_Violations);

disp(Results)

% Export CSV
writetable(Results,...
    'MATPOWER_Corrective_Results.csv');

fprintf('\nCorrective action analysis completed.\n');