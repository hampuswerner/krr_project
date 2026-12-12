
% ==================================================
% Task 6: Knowledge-Based Reasoning and Decision-Making
% Production-job assignment using ASP
% ==================================================

% 1. Derive available machines.
% A machine is available when it is idle.

available(M) :-
    machine(M),
    machine_state(M, idle).


% 2. Derive ready production jobs.
% A job is ready when it is waiting and has a next operation.

ready_job(J) :-
    job(J),
    job_state(J, waiting),
    next_operation(J, _).


% 3. Identify suitable job-machine pairs.
% The machine must be available and capable of performing
% the job's required next operation.

suitable(J, M) :-
    ready_job(J),
    available(M),
    next_operation(J, O),
    capable(M, O).


% 4. Generate alternative job-machine assignments.
% ASP can choose whether to assign a ready job to a suitable machine.

{ assign(J, M) : suitable(J, M) } :-
    ready_job(J).


% 5. Integrity constraints.

% A job cannot be assigned to more than one machine.
:- assign(J, M1), assign(J, M2), M1 != M2.

% A machine cannot process more than one job at a time.
:- assign(J1, M), assign(J2, M), J1 != J2.

% Only suitable job-machine pairs can be assigned.
:- assign(J, M), not suitable(J, M).

% Unavailable machines cannot receive new assignments.
:- assign(J, M), not available(M).


% 6. Optimization.
% Prefer assigning as many ready jobs as possible.

#maximize { 1,J,M : assign(J,M) }.


% 7. Display the results.

#show available/1.
#show ready_job/1.
#show suitable/2.
#show assign/2.
