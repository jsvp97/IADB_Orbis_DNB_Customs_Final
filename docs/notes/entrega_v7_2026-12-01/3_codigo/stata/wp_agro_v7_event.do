* =====================================================================================================================
* wp_agro_v7_event.do  --  event studies of round v7 (especificaciones_estimaciones_v7_2026-11-30), HS 2007 base
*
*   StataMP-64.exe /e do <copy of this file> <level> <block> [trend]   (run each job from its own copy in its own folder)
*   trend (2026-12-01, optional; output ev7_<level>_<block>_<trend>.dta):
*     lt  cell x stack linear trend over the full window (absorb cs#c.year, OLS and PPML). Within a stack k = year - g,
*         so a common linear trend of the treated cells is collinear with the event dummies: a second reference period
*         is needed and k = -4 is left out with k = -1 (pre-trend test: b-3 = b-2 = 0; anyXL b-3 = 0). No HonestDiD.
*     pt  cell x stack linear trend estimated on the untreated years only (controls: every year; treated: k <= -1;
*         at least two years), extrapolated and subtracted from the outcome before the event study (the trend
*         correction of Borusyak, Jaravel and Spiess). OLS only: PPML rows are not run. No HonestDiD.
*     Under a trend, rpmain also runs NEWL and anyXL with R(g) (the v6 rule, tests T5 and T6).
*   Inputs : data/intermediate/wp_hs07/v7/ev7_<A|B>_<stk|plc>.dta, ev7_A_sec.dta, ev7_A_last.dta (wp_agro_v7_events.py)
*   Output : output/wp_2012_2018_hs07/agro/v7/ev7_<level>_<block>.dta (+ honest_v7_*.txt)
*
*   level A (origin x product, N1), EV2 = cell x stack + origin x year x stack, cluster CL-op (cell)
*     rpmain   V7-02: full list with R+(g), PPML for NL and NEWL, averages 0-2, 1-2 and 0-4, pre-trend test (anyXL: b-3 = 0);
*              cluster variants CL-hs6 and CL-hs4 for NEWL and anyXL; HonestDiD for K2 (NEWL) and K3 (anyXL)
*     rpcohort V7-11 (d): Treat x k x cohort under R+(g), five outcomes
*     rpchk    V7-02 robustness of NEWL under R+(g); V7-11 (b) rules and (c) fixed effects for the five outcomes
*     rpplc    placebo at g - 3 with R+(g - 3) for both groups (K2, K3)
*     newlh    V7-03: NEWL_h with R(g) and R+(g), and by cohort
*     het7     V7-08 / V7-12 G: Treat x k x group, cuts C1, C3, type, rauch_bin_lib, stage x KLhi_s, R+(g); hetplc7 = placebo
*     ring     V6-19 with R(g) and R+(g): ring_NL, ring_NEWL (and ring_lnNL), cluster CL-oh; variant single treated HS6
*     decomp   V6-20 with R(g) and R+(g): the parts of NEWL
*     second   V6-21: second MNE (controls: exactly one MNE in the stack years); interactions with high_PCI (C1) and FIELD
*     last     V6-30: last MNE leaves (controls: an MNE in every stack year); interaction with FIELD
*   level B (origin x destination x product, N6, expansion event (ii)), EV6 = cell x stack + o x d x year x stack +
*            o x p x year x stack, cluster CL-B (od and op)
*     dmain    V7-09 A: short list + NEWL_inc and NEWL_newp, R+(g), EV6; PPML for NEWL and NL
*     dfe      V7-09 B: EV6c (+ d x HS2 x year) and EV6h (+ d x HS4 x year); cluster CL2 and CL2-d for NEWL (EV6, EV6c)
*     dgrp     V7-09 C: Treat x k x destination group (parent country, served by the group, rest), EV6 and EV6c; hi_d, lac_d
*     dE       V7-09 E: placebo (EV6, EV6c) with R+(g - 3), fixed composition, by cohort, without hs_chg, without each origin
*     het7     V7-08 (N6) and V7-09 D; hetplc7 = placebo by group
*     var      V7-11 (b) rules and (c) fixed effects (EV3, EV6, EV6c, EV6h), outcomes NEWL lnNL lnX
* =====================================================================================================================
version 18
clear all
set more off
set matsize 5000
args level block trend
global ROOT "C:\Sebas BID\Orbis_DNB_Customs_Final"
global V7   "$ROOT/data/intermediate/wp_hs07/v7"
global OUT  "$ROOT/output/wp_2012_2018_hs07/agro/v7"
cap mkdir "$ROOT/output/wp_2012_2018_hs07/agro"
cap mkdir "$OUT"
global EVV "ev_m4 ev_m3 ev_m2 ev_p0 ev_p1 ev_p2 ev_p3 ev_p4"
global TREND "`trend'"
global TRABS ""
if "`trend'" == "lt" {
    global EVV "ev_m3 ev_m2 ev_p0 ev_p1 ev_p2 ev_p3 ev_p4"
    global TRABS "cs#c.year"
}
local TSUF = cond("`trend'" == "", "", "_`trend'")

* ---------------------------------------------------------------------------------------------------------------------
capture program drop putrow
program define putrow
    args term b se p N nt nc
    post $HH ("$L") ("$BLK") ("$RULE") ("$VAR") ("$GRP") ("$Y") ("$EST") ("$FEC") ("$CLC") ("`term'") (`b') (`se') (`p') (`N') (`nt') (`nc') ("ok")
end
capture program drop putfail
program define putfail
    args msg
    post $HH ("$L") ("$BLK") ("$RULE") ("$VAR") ("$GRP") ("$Y") ("$EST") ("$FEC") ("$CLC") ("none") (.) (.) (.) (0) (0) (0) ("`msg'")
end

capture program drop mkev
program define mkev
    cap drop ev_*
    foreach j in 4 3 2 {
        qui gen byte ev_m`j' = treat * (k == -`j')
    }
    foreach j in 0 1 2 3 4 {
        qui gen byte ev_p`j' = treat * (k == `j')
    }
end

capture program drop avgpost
program define avgpost
    * averages 0-2, 1-2 and 0-4 and the pre-trend test (b-3 = b-2 = 0; anyXL: b-3 = 0, V7-01 point 2)
    args N
    local have ""
    foreach t of global EVV {
        capture local sx = _se[`t']
        if _rc continue
        if "`sx'" == "" continue
        if `sx' > 0 & `sx' < . local have "`have' `t'"
    }
    foreach h in "02" "12" "04" {
        local a = substr("`h'", 1, 1)
        local z = substr("`h'", 2, 1)
        local s ""
        local n 0
        forvalues j = `a'/`z' {
            if strpos(" `have' ", " ev_p`j' ") {
                local s "`s' + ev_p`j'"
                local ++n
            }
        }
        if `n' > 0 {
            capture lincom (0 `s') / `n'
            if _rc == 0 putrow Avg`h' `r(estimate)' `r(se)' `r(p)' `N' `n' .
        }
    }
    local pret "ev_m3 ev_m2"
    if "$Y" == "anyXL" local pret "ev_m3"
    local pre ""
    foreach t of local pret {
        if strpos(" `have' ", " `t' ") local pre "`pre' `t'"
    }
    if "`pre'" != "" {
        capture test `pre'
        if _rc == 0 putrow pre_test . . `r(p)' `N' `=wordcount("`pre'")' .
    }
end

capture program drop es
program define es
    * one stacked event study. args: y est(ols|ppml) absorb clusters. Sample: global IFC.
    args y est abs clus
    global Y "`y'"
    global EST "`est'"
    qui count if $IFC & `y' < .
    if r(N) == 0 {
        putfail "empty sample"
        exit
    }
    local evs "$EVV"
    if inlist("`y'", "N", "D") local evs "ev_p0 ev_p1 ev_p2 ev_p3 ev_p4"
    * terms whose outcome has no variance among the treated at that k (zero by construction) are left out and reported as such
    local use ""
    foreach t of local evs {
        qui sum `y' if `t' == 1 & $IFC
        if r(N) > 0 & (r(sd) > 0 | inlist("`y'", "N", "D")) local use "`use' `t'"
        else if r(N) > 0 local zero "`zero' `t'"
    }
    if "`est'" == "ppml" & "$TREND" == "pt" {
        putfail "PPML not run with the pre-period trend"
        exit
    }
    if "`est'" == "ols" capture reghdfe `y' `use' if $IFC, absorb(`abs' $TRABS) vce(cluster `clus')
    if "`est'" == "ppml" capture ppmlhdfe `y' `use' if $IFC, absorb(`abs' $TRABS) vce(cluster `clus')
    if _rc {
        putfail "error `=_rc'"
        exit
    }
    local N = e(N)
    tempvar s
    qui gen byte `s' = e(sample)
    local c1 : word 1 of `clus'
    foreach t of global EVV {
        local term = cond(substr("`t'", 4, 1) == "m", "Tm" + substr("`t'", 5, 1), "Tp" + substr("`t'", 5, 1))
        local bb = .
        local ss = .
        if strpos(" `use' ", " `t' ") {
            capture local bb = _b[`t']
            if _rc local bb = .
            capture local ss = _se[`t']
            if _rc local ss = .
        }
        if `ss' == 0 | `ss' >= . {
            local bb = .
            local ss = .
        }
        if strpos(" `zero' ", " `t' ") {
            putrow `term'_zero 0 . . `N' . .
            continue
        }
        qui distinct cell if `s' & `t' == 1
        local nt = r(ndistinct)
        qui distinct `c1' if `s' & `t' == 1
        local nc = r(ndistinct)
        putrow `term' `bb' `ss' (2*normal(-abs(`bb'/`ss'))) `N' `nt' `nc'
    }
    avgpost `N'
    qui distinct cell if `s' & treat == 1
    local ntr = r(ndistinct)
    qui distinct cell if `s' & treat == 0
    local nco = r(ndistinct)
    putrow cells . . . `N' `ntr' `nco'
    foreach c of local clus {
        qui distinct `c' if `s'
        putrow clusters_`c' . . . `N' `r(ndistinct)' .
    }
    * mean of the outcome in g - 1, treated and controls (A.8 point 1)
    qui sum `y' if `s' & treat == 1 & k == -1, detail
    if r(N) > 0 putrow mean_gm1_treated `r(mean)' . `r(p50)' `r(N)' . .
    qui sum `y' if `s' & treat == 0 & k == -1
    if r(N) > 0 putrow mean_gm1_controls `r(mean)' . . `r(N)' . .
end

capture program drop honest7
program define honest7
    * Rambachan and Roth on the average of k = 0 to 2 (k = 1 and 2 for anyXL); args y abs clus tag
    args y abs clus tag
    if "$TREND" != "" exit
    capture reghdfe `y' $EVV if $IFC, absorb(`abs' $TRABS) vce(cluster `clus')
    if _rc exit
    if "`y'" == "anyXL" matrix lv = (0 \ 1/2 \ 1/2 \ 0 \ 0)
    else matrix lv = (1/3 \ 1/3 \ 1/3 \ 0 \ 0)
    log using "$OUT/honest_v7_${L}_`tag'_`y'.txt", text replace name(hd)
    di "HONEST RM `y' `tag'"
    capture noisily honestdid, pre(1/3) post(4/8) mvec(0(0.1)2) l_vec(lv)
    di "HONEST SD `y' `tag'"
    capture noisily honestdid, pre(1/3) post(4/8) mvec(0(0.02)0.3) l_vec(lv) delta(sd)
    log close hd
end

capture program drop hetrun
program define hetrun
    * Treat x k x group; args: y cut(variable, string or numeric) abs clus. Sample: global IFC. Groups "Not classified"
    * enter the regression but not the equality test. Reports group coefficients, Avg02 (and Avg12), pre-trend p by group,
    * baseline means, p of equality of the averages and of the pre-period coefficients.
    args y cut abs clus
    global Y "`y'"
    global EST "ols"
    cap drop gcut
    cap label drop gcut
    capture confirm string variable `cut'
    if _rc == 0 egen gcut = group(`cut') if treat == 1, label
    else {
        qui gen gcut = `cut' + 1 if treat == 1
    }
    qui replace gcut = 0 if treat == 0
    qui levelsof gcut if treat == 1 & $IFC, local(gs)
    local X ""
    foreach g of local gs {
        foreach t of global EVV {
            cap drop `t'_g`g'
            if inlist("`y'", "N", "D") & substr("`t'", 4, 1) == "m" continue
            qui gen byte `t'_g`g' = `t' * (gcut == `g')
            qui sum `y' if `t'_g`g' == 1 & $IFC
            if r(N) > 0 & (r(sd) > 0 | inlist("`y'", "N", "D")) local X "`X' `t'_g`g'"
        }
    }
    capture reghdfe `y' `X' if $IFC, absorb(`abs' $TRABS) vce(cluster `clus')
    if _rc {
        putfail "error `=_rc'"
        exit
    }
    local N = e(N)
    local avg2 ""
    local avg1 ""
    local gsok ""
    foreach g of local gs {
        capture local lab : label (gcut) `g'
        if _rc | "`lab'" == "`g'" local lab "`cut'=`=`g'-1'"
        global GRP "`lab'"
        qui distinct cell if e(sample) & treat == 1 & gcut == `g'
        local ntg = r(ndistinct)
        qui sum `y' if $IFC & treat == 1 & gcut == `g' & k == -1
        if r(N) > 0 putrow base_mean_treated `r(mean)' . . `r(N)' `ntg' .
        local s02 ""
        local n02 0
        local s12 ""
        local n12 0
        local pres ""
        foreach t of global EVV {
            capture local se_ = _se[`t'_g`g']
            if _rc continue
            if `se_' == 0 continue
            local term = cond(substr("`t'", 4, 1) == "m", "Tm" + substr("`t'", 5, 1), "Tp" + substr("`t'", 5, 1))
            putrow `term' `=_b[`t'_g`g']' `se_' (2*normal(-abs(_b[`t'_g`g']/`se_'))) `N' `ntg' .
            if inlist("`t'", "ev_p0", "ev_p1", "ev_p2") {
                local s02 "`s02' + `t'_g`g'"
                local ++n02
            }
            if inlist("`t'", "ev_p1", "ev_p2") {
                local s12 "`s12' + `t'_g`g'"
                local ++n12
            }
            if "`t'" == "ev_m3" | ("`t'" == "ev_m2" & "`y'" != "anyXL") local pres "`pres' `t'_g`g'"
        }
        foreach h in 02 12 {
            if `n`h'' > 0 {
                capture lincom (0 `s`h'') / `n`h''
                if _rc == 0 putrow Avg`h' `r(estimate)' `r(se)' `r(p)' `N' `ntg' `n`h''
                local ws : display %9.6f 1 / `n`h''
                local ws = trim("`ws'")
                local lin = subinstr("`s`h''", "+ ", "+`ws'*", .)
                local lin = subinstr("`lin'", " ", "", .)
                if strpos("`lab'", "Not classified") == 0 {
                    local avg`=substr("`h'",1,1)' "`avg`=substr("`h'",1,1)'' 0`lin'"
                    if "`h'" == "02" local gsok "`gsok' `g'"
                }
            }
        }
        if "`pres'" != "" {
            capture test `pres'
            if _rc == 0 putrow pre_test . . `r(p)' `N' `ntg' .
        }
    }
    global GRP "all groups"
    foreach h in 0 1 {
        local na = wordcount("`avg`h''")
        if `na' >= 2 {
            local first : word 1 of `avg`h''
            local eqs ""
            forvalues i = 2/`na' {
                local w : word `i' of `avg`h''
                local eqs "`eqs' (`first'=`w')"
            }
            capture test `eqs'
            if _rc == 0 putrow p_equal_avg`h'2 . . `r(p)' `N' `na' .
        }
    }
    local na = wordcount("`gsok'")
    if `na' >= 2 {
        local eq ""
        foreach t in ev_m3 ev_m2 {
            local first ""
            foreach g of local gsok {
                capture local se_ = _se[`t'_g`g']
                if _rc continue
                if `se_' == 0 continue
                if "`first'" == "" local first "`t'_g`g'"
                else local eq "`eq' (`first' = `t'_g`g')"
            }
        }
        if "`eq'" != "" {
            capture test `eq'
            if _rc == 0 putrow p_equal_pre . . `r(p)' `N' . .
        }
    }
    global GRP "all"
end

capture program drop cohortrun
program define cohortrun
    * Treat x k x cohort; args y abs clus
    args y abs clus
    global Y "`y'"
    global EST "ols"
    local X ""
    foreach g in 2014 2015 2016 2017 2018 {
        foreach t of global EVV {
            if inlist("`y'", "N", "D") & substr("`t'", 4, 1) == "m" continue
            cap drop `t'_`g'
            qui gen byte `t'_`g' = `t' * (stack == `g')
            qui sum `y' if `t'_`g' == 1 & $IFC
            if r(N) > 0 & (r(sd) > 0 | inlist("`y'", "N", "D")) local X "`X' `t'_`g'"
        }
    }
    capture reghdfe `y' `X' if $IFC, absorb(`abs' $TRABS) vce(cluster `clus')
    if _rc {
        putfail "error `=_rc'"
        exit
    }
    local N = e(N)
    local wsum 0
    local wexp ""
    foreach g in 2014 2015 2016 2017 2018 {
        qui distinct cell if e(sample) & treat == 1 & stack == `g'
        local n`g' = r(ndistinct)
        local s ""
        local n 0
        foreach t of global EVV {
            capture local se_ = _se[`t'_`g']
            if _rc continue
            if `se_' == 0 continue
            local term = cond(substr("`t'", 4, 1) == "m", "Tm" + substr("`t'", 5, 1), "Tp" + substr("`t'", 5, 1))
            putrow `term'_c`g' `=_b[`t'_`g']' `se_' (2*normal(-abs(_b[`t'_`g']/`se_'))) `N' `n`g'' .
            if inlist("`t'", "ev_p0", "ev_p1", "ev_p2") {
                local s "`s' + `t'_`g'"
                local ++n
            }
        }
        if `n' > 0 {
            capture lincom (0 `s') / `n'
            if _rc == 0 putrow Avg02_c`g' `r(estimate)' `r(se)' `r(p)' `N' `n`g'' `n'
            local wexp "`wexp' + `n`g'' * (0 `s') / `n'"
            local wsum = `wsum' + `n`g''
        }
    }
    if `wsum' > 0 {
        capture lincom (0 `wexp') / `wsum'
        if _rc == 0 putrow AvgW02 `r(estimate)' `r(se)' `r(p)' `N' `wsum' .
    }
end

* ---------------------------------------------------------------------------------------------------------------------
tempname HH
global HH "`HH'"
global L "`level'"
global BLK "`block'"
global RULE "R+(g)"
global VAR "main"
global GRP "all"
global Y ""
global EST "ols"
postfile `HH' str2 level str8 block str8 rule str60 variant str48 group str14 outcome str5 est str6 fe str10 clus str20 term ///
    double b se p N ntreat nclus str80 status using "$OUT/ev7_`level'_`block'`TSUF'.dta", replace

* ---- data
local f "stk"
if inlist("`block'", "rpplc", "hetplc7") local f "plc"
if "`block'" == "second" local f "sec"
if "`block'" == "last" local f "last"
use "$V7/ev7_`level'_`f'.dta", clear
mkev
qui gen XL_ppml = XL
egen cs = group(cell stack)
egen oys = group(country_orig year stack)
egen hs4n = group(hs4)
egen hs6n = group(hs)
egen orign = group(country_orig)
if "`level'" == "A" {
    egen tys = group(type year stack)
    egen h2ys = group(hs2 year stack)
    egen h4ys = group(hs4 year stack)
    egen h6ys = group(hs year stack)
    egen ohn = group(country_orig hs4)
    global ABS "cs oys"
    global FEMAIN "EV2"
    global CL "cell"
    global CLMAIN "CL-op"
    global FULL "anyXL lnXL XL_ppml lnX NL lnNL NEWL EXITL SURVL N D"
    global SHORT "lnX lnXL lnNL anyXL NEWL N D"
    global FIVE "NEWL anyXL lnXL lnX NL"
}
if "`level'" == "B" {
    egen odys = group(country_orig dest year stack)
    egen opys = group(country_orig hs year stack)
    egen dh2ys = group(dest hs2 year stack)
    egen dh4ys = group(dest hs4 year stack)
    egen destn = group(dest)
    global ABS "cs odys opys"
    global FEMAIN "EV6"
    global CL "od op"
    global CLMAIN "CL-B"
    global SHORT "lnX lnXL lnNL anyXL NEWL N D"
    global FIVE "NEWL lnNL lnX"
    * the expansion event (ii) with all never-treated controls (panel D of V6-13)
    global EXP "((treat == 1 & etype == 2) | treat == 0)"
}
global FEC "$FEMAIN"
global CLC "$CLMAIN"
if "$TREND" == "pt" {
    * trend of each cell x stack on its untreated years, extrapolated and subtracted (outcomes kept under their names)
    foreach y in anyXL lnXL lnX XL NL lnNL NEWL EXITL SURVL N D NEWL_h NEWL_clean NEWL_fw NEWL_inc NEWL_newp ring_NL ring_NEWL ///
                 ring_lnNL NEWL_denovo NEWL_div NEWL_div_hs4 NEWL_div_other NEWL_persist NEWL_oneoff NEWL_samedest NEWL_otherdest {
        capture confirm numeric variable `y'
        if _rc continue
        tempvar u nu mt my sxy sxx
        qui gen byte `u' = (treat == 0 | k <= -1) & `y' < .
        qui bys cs: egen `nu' = total(`u')
        qui bys cs: egen `mt' = mean(cond(`u', year, .))
        qui bys cs: egen `my' = mean(cond(`u', `y', .))
        qui bys cs: egen `sxy' = total(cond(`u', (year - `mt') * (`y' - `my'), .))
        qui bys cs: egen `sxx' = total(cond(`u', (year - `mt')^2, .))
        qui replace `y' = `y' - (`my' + (`sxy' / `sxx') * (year - `mt')) if `nu' >= 2 & `sxx' > 0 & `sxx' < .
        qui replace `y' = . if !(`nu' >= 2 & `sxx' > 0 & `sxx' < .)
        drop `u' `nu' `mt' `my' `sxy' `sxx'
    }
}
global RP "inRp == 1"
if "`level'" == "B" global RP "inRp == 1 & $EXP"

* =====================================================================================================================
if "`block'" == "rpmain" & "`level'" == "A" {
    global IFC "$RP"
    foreach y of global FULL {
        local est = cond("`y'" == "XL_ppml", "ppml", "ols")
        es `y' `est' "$ABS" "$CL"
        if inlist("`y'", "NL", "NEWL") {
            global VAR "PPML"
            es `y' ppml "$ABS" "$CL"
            global VAR "main"
        }
    }
    foreach y in NEWL anyXL {
        global VAR "cluster HS6 product"
        global CLC "CL-hs6"
        es `y' ols "$ABS" "hs6n"
        global VAR "cluster HS4 heading"
        global CLC "CL-hs4"
        es `y' ols "$ABS" "hs4n"
        global CLC "$CLMAIN"
        global VAR "main"
    }
    if "$TREND" != "" {
        global RULE "R(g)"
        global IFC "inR == 1"
        foreach y in NEWL anyXL lnXL lnX NL {
            es `y' ols "$ABS" "$CL"
        }
        global RULE "R+(g)"
        global IFC "$RP"
    }
    honest7 NEWL "$ABS" "$CL" rplus
    honest7 anyXL "$ABS" "$CL" rplus
}

* =====================================================================================================================
if "`block'" == "rpcohort" {
    global IFC "$RP"
    foreach y of global FIVE {
        cohortrun `y' "$ABS" "$CL"
    }
    foreach y in N D {
        cohortrun `y' "$ABS" "$CL"
    }
}

* =====================================================================================================================
if "`block'" == "rpchk" & "`level'" == "A" {
    * support of EV8 and EV9 under R+(g)
    bys stack hs4: egen c4 = max(treat == 0 & inRp == 1)
    bys stack hs: egen c6 = max(treat == 0 & inRp == 1)
    global Y "support"
    global VAR "support"
    qui distinct cell if treat == 1 & inRp == 1
    local nt = r(ndistinct)
    qui distinct cell if treat == 1 & inRp == 1 & c4 == 1
    putrow support_EV8 . . . . `r(ndistinct)' `nt'
    qui distinct cell if treat == 1 & inRp == 1 & c6 == 1
    putrow support_EV9 . . . . `r(ndistinct)' `nt'
    * V7-02 robustness rows of NEWL
    global IFC "$RP"
    global Y "NEWL"
    foreach f in EV8 EV9 {
        global VAR "`f'"
        global FEC "`f'"
        local ab = cond("`f'" == "EV8", "cs oys h4ys", "cs oys h6ys")
        es NEWL ols "`ab'" "cell"
    }
    global FEC "EV2"
    global VAR "without the 2017 cohort"
    global IFC "$RP & stack != 2017"
    es NEWL ols "$ABS" "cell"
    levelsof country_orig, local(origs)
    foreach o of local origs {
        global VAR "without `o'"
        global IFC `"$RP & country_orig != "`o'""'
        es NEWL ols "$ABS" "cell"
    }
    global VAR "without products with hs_chg = 1"
    global IFC "$RP & hs_chg == 0"
    es NEWL ols "$ABS" "cell"
    global IFC "$RP"
    global VAR "NEWL_h (new to the heading)"
    es NEWL_h ols "$ABS" "cell"
    global VAR "NEWL_clean (without big and dest_subset)"
    es NEWL_clean ols "$ABS" "cell"
    global VAR "fixed composition"
    global IFC "$RP & stack <= 2016 & k >= -2 & k <= 2"
    es NEWL ols "$ABS" "cell"
    * V7-11 (b) rules and (c) fixed effects, five outcomes
    foreach y of global FIVE {
        foreach r in R Rp R3 R0 FC {
            if "`r'" == "R" {
                global IFC "inR == 1"
                global RULE "R(g)"
            }
            if "`r'" == "Rp" {
                global IFC "inRp == 1"
                global RULE "R+(g)"
            }
            if "`r'" == "R3" {
                global IFC "inR3 == 1"
                global RULE "R3(g)"
            }
            if "`r'" == "R0" {
                global IFC "1"
                global RULE "R0"
            }
            if "`r'" == "FC" {
                global IFC "inRp == 1 & stack <= 2016 & k >= -2 & k <= 2"
                global RULE "R+ fixcomp"
            }
            global VAR "(b) rule"
            global FEC "EV2"
            es `y' ols "$ABS" "cell"
        }
        global RULE "R+(g)"
        global IFC "inRp == 1"
        foreach f in EV3 EV4 EV8 EV9 {
            global VAR "(c) fixed effects"
            global FEC "`f'"
            if "`f'" == "EV3" local ab "cs oys tys"
            if "`f'" == "EV4" local ab "cs oys h2ys"
            if "`f'" == "EV8" local ab "cs oys h4ys"
            if "`f'" == "EV9" local ab "cs oys h6ys"
            es `y' ols "`ab'" "cell"
        }
        global FEC "EV2"
    }
    global VAR "fixed composition"
    global IFC "inRp == 1 & stack <= 2016 & k >= -2 & k <= 2"
    honest7 NEWL "$ABS" "cell" rplus_fixcomp
}

* =====================================================================================================================
if "`block'" == "rpplc" {
    global IFC "$RP"
    global VAR "placebo at g - 3, R+(g - 3) in both groups"
    if "`level'" == "A" {
        foreach y in anyXL lnXL lnX NL lnNL NEWL {
            es `y' ols "$ABS" "$CL"
        }
    }
    if "`level'" == "B" {
        foreach y in NEWL lnNL lnX anyXL lnXL {
            global FEC "EV6"
            es `y' ols "$ABS" "$CL"
            global FEC "EV6c"
            es `y' ols "$ABS dh2ys" "$CL"
        }
    }
}

* =====================================================================================================================
if "`block'" == "newlh" & "`level'" == "A" {
    foreach r in R Rp {
        global IFC = cond("`r'" == "R", "inR == 1", "inRp == 1")
        global RULE = cond("`r'" == "R", "R(g)", "R+(g)")
        global VAR "NEWL_h"
        es NEWL_h ols "$ABS" "cell"
        global VAR "NEWL_h by cohort"
        cohortrun NEWL_h "$ABS" "cell"
    }
}

* =====================================================================================================================
if inlist("`block'", "het7", "hetplc7") {
    global IFC "$RP"
    local cuts "high_PCI cx_t13 type rauch_bin_lib stage_KL"
    if "`level'" == "A" local outs "NEWL anyXL lnX N D"
    if "`level'" == "B" local outs "NEWL lnNL lnX N D"
    foreach cut of local cuts {
        foreach y of local outs {
            global VAR "`cut'"
            hetrun `y' `cut' "$ABS" "$CL"
            if "`level'" == "A" & inlist("`y'", "NEWL", "anyXL") {
                global CLC "CL-hs4"
                hetrun `y' `cut' "$ABS" "hs4n"
                global CLC "$CLMAIN"
            }
        }
    }
}

* =====================================================================================================================
if "`block'" == "ring" & "`level'" == "A" {
    foreach r in R Rp {
        global IFC = cond("`r'" == "R", "inR == 1", "inRp == 1")
        global RULE = cond("`r'" == "R", "R(g)", "R+(g)")
        global CLC "CL-oh"
        foreach y in ring_NL ring_NEWL ring_lnNL {
            global VAR "ring: other HS6 of the heading"
            es `y' ols "$ABS" "ohn"
            global VAR "ring, headings with a single treated HS6"
            global IFC0 "$IFC"
            global IFC "$IFC0 & ring_single == 1"
            es `y' ols "$ABS" "ohn"
            global IFC "$IFC0"
        }
    }
}

* =====================================================================================================================
if "`block'" == "decomp" & "`level'" == "A" {
    foreach r in R Rp {
        global IFC = cond("`r'" == "R", "inR == 1", "inRp == 1")
        global RULE = cond("`r'" == "R", "R(g)", "R+(g)")
        global VAR "parts of NEWL"
        foreach y in NEWL NEWL_denovo NEWL_div NEWL_div_hs4 NEWL_div_other NEWL_persist NEWL_oneoff NEWL_samedest NEWL_otherdest {
            es `y' ols "$ABS" "cell"
        }
    }
}

* =====================================================================================================================
if inlist("`block'", "second", "last") & "`level'" == "A" {
    global IFC "1"
    global RULE = cond("`block'" == "second", "second", "last")
    if "`block'" == "second" local outs "lnX lnXL lnNL anyXL NEWL N D"
    else local outs "lnX lnXL anyXL N D"
    global VAR = cond("`block'" == "second", "second MNE", "last MNE leaves")
    foreach y of local outs {
        es `y' ols "$ABS" "cell"
    }
    if "`block'" == "second" local cuts "high_PCI FIELD"
    else local cuts "FIELD"
    foreach cut of local cuts {
        foreach y in lnX lnXL {
            global VAR "`cut'"
            hetrun `y' `cut' "$ABS" "cell"
        }
        if "`block'" == "last" {
            global VAR "`cut'"
            hetrun anyXL `cut' "$ABS" "cell"
        }
    }
}

* =====================================================================================================================
if "`block'" == "dmain" & "`level'" == "B" {
    global IFC "$RP"
    foreach y in lnX lnXL lnNL anyXL NEWL NEWL_inc NEWL_newp NL N D {
        es `y' ols "$ABS" "$CL"
    }
    foreach y in NEWL NL {
        global VAR "PPML"
        es `y' ppml "$ABS" "$CL"
    }
    global VAR "main"
}

* =====================================================================================================================
if "`block'" == "dfe" & "`level'" == "B" {
    global IFC "$RP"
    foreach f in EV6c EV6h {
        global FEC "`f'"
        local ab = cond("`f'" == "EV6c", "$ABS dh2ys", "$ABS dh4ys")
        global VAR "main"
        foreach y in lnX lnXL lnNL anyXL NEWL NEWL_inc NEWL_newp N D {
            es `y' ols "`ab'" "$CL"
        }
    }
    foreach f in EV6 EV6c {
        global FEC "`f'"
        local ab = cond("`f'" == "EV6", "$ABS", "$ABS dh2ys")
        global VAR "cluster CL2 (od and HS4)"
        global CLC "CL2"
        es NEWL ols "`ab'" "od hs4n"
        global VAR "cluster CL2-d (destination and HS4)"
        global CLC "CL2-d"
        es NEWL ols "`ab'" "destn hs4n"
        global CLC "$CLMAIN"
    }
    global FEC "EV6c"
    honest7 NEWL "$ABS dh2ys" "$CL" k4
}

* =====================================================================================================================
if "`block'" == "dgrp" & "`level'" == "B" {
    global IFC "$RP"
    foreach f in EV6 EV6c {
        global FEC "`f'"
        local ab = cond("`f'" == "EV6", "$ABS", "$ABS dh2ys")
        foreach cut in dgroup hi_d lac_d {
            foreach y in NEWL lnNL lnX {
                if "`cut'" != "dgroup" & "`y'" != "NEWL" continue
                global VAR "`cut'"
                hetrun `y' `cut' "`ab'" "$CL"
            }
        }
    }
}

* =====================================================================================================================
if "`block'" == "dE" & "`level'" == "B" {
    global IFC "$RP"
    global VAR "fixed composition"
    global IFC "$RP & stack <= 2016 & k >= -2 & k <= 2"
    foreach y in NEWL lnNL lnX {
        es `y' ols "$ABS" "$CL"
    }
    global IFC "$RP"
    global VAR "by cohort"
    foreach y in NEWL lnNL lnX {
        cohortrun `y' "$ABS" "$CL"
    }
    global VAR "without products with hs_chg = 1"
    global IFC "$RP & hs_chg == 0"
    foreach y in NEWL lnNL lnX {
        es `y' ols "$ABS" "$CL"
    }
    global FEC "EV6c"
    es NEWL ols "$ABS dh2ys" "$CL"
    global FEC "EV6"
    levelsof country_orig, local(origs)
    foreach o of local origs {
        global VAR "without `o'"
        global IFC `"$RP & country_orig != "`o'""'
        es NEWL ols "$ABS" "$CL"
    }
}

* =====================================================================================================================
if "`block'" == "var" & "`level'" == "B" {
    foreach y of global FIVE {
        foreach r in R Rp R3 R0 FC {
            if "`r'" == "R" {
                global IFC "inR == 1 & $EXP"
                global RULE "R(g)"
            }
            if "`r'" == "Rp" {
                global IFC "inRp == 1 & $EXP"
                global RULE "R+(g)"
            }
            if "`r'" == "R3" {
                cap gen byte inR3 = 0
                global IFC "inR3 == 1 & $EXP"
                global RULE "R3(g)"
            }
            if "`r'" == "R0" {
                global IFC "$EXP"
                global RULE "R0"
            }
            if "`r'" == "FC" {
                global IFC "inRp == 1 & $EXP & stack <= 2016 & k >= -2 & k <= 2"
                global RULE "R+ fixcomp"
            }
            global VAR "(b) rule"
            global FEC "EV6"
            es `y' ols "$ABS" "$CL"
        }
        global RULE "R+(g)"
        global IFC "$RP"
        global VAR "(c) fixed effects"
        global FEC "EV3"
        es `y' ols "cs odys" "$CL"
    }
}

postclose `HH'
