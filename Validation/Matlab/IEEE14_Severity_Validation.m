clc
clear
define_constants;

mpc = loadcase('case14');

opt = mpoption('verbose',0,'out.all',0,...
               'pf.enforce_q_lims',0);

% PGLib ratings from original Python project
% From bus, To bus, Rating (MVA)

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

% Match ratings with MATPOWER branches
pairs = sort(mpc.branch(:,[F_BUS T_BUS]),2);

[matched,loc] = ismember(pairs,ratings(:,1:2),'rows');

assert(all(matched),'Branch rating mismatch');

rate = ratings(loc,3);

% Select the same 15 transmission lines
lines = ratings([1:7 11:13 16:20],1:2);

n = size(lines,1);

MaxLoading = zeros(n,1);
Overloads = zeros(n,1);
Severity = zeros(n,1);
VoltageViolations = zeros(n,1);
CriticalBranch = strings(n,1);

for i = 1:n

    temp = mpc;

    % Disconnect one transmission line
    idx = find(ismember(pairs,lines(i,:),'rows'));

    assert(numel(idx)==1,'Branch mismatch');

    temp.branch(idx,BR_STATUS) = 0;

    % Run AC power flow
    r = runpf(temp,opt);

    assert(r.success,'Power flow failed');

    % Apparent power at both branch ends
    Sf = hypot(r.branch(:,PF),r.branch(:,QF));

    St = hypot(r.branch(:,PT),r.branch(:,QT));

    % Branch loading percentage
    Loading = 100*max(Sf,St)./rate;

    Loading(idx) = 0;

    % Maximum loading
    [MaxLoading(i),k] = max(Loading);

    CriticalBranch(i) = sprintf('%d-%d',...
        pairs(k,1),pairs(k,2));

    % Number of overloaded branches
    Overloads(i) = sum(Loading > 100);

    % Voltage violations
    V = r.bus(:,VM);

    VoltageViolations(i) = sum(V<0.95 | V>1.05);

    % Voltage severity
    Vexcess = sum(max(0,0.95-V)) + ...
              sum(max(0,V-1.05));

    % Loading severity
    Lexcess = sum(max(0,Loading-100));

    % Original Python severity formula
    Severity(i) = Vexcess/0.05 + Lexcess/100;

end

% Create results table
Results = table(lines(:,1),lines(:,2),...
    MaxLoading,CriticalBranch,Overloads,...
    VoltageViolations,Severity,...
    'VariableNames',{'FromBus','ToBus',...
    'MaxLoading','CriticalBranch','Overloads',...
    'VoltageViolations','Severity'});

% Rank contingencies
Results = sortrows(Results,'Severity','descend');

Results.Rank = (1:n)';

Results = movevars(Results,'Rank','Before',1);

% Display results
disp(Results)

% Export results
writetable(Results,'MATPOWER_Severity_Results.csv');

fprintf('\nSeverity analysis completed.\n');