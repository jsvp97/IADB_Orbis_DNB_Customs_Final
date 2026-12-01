* =====================================================================================================================
* 17_wp_extract_activity_codes.do  --  activity codes of the matched exporters (round v7, V6-28 of the agro paper)
*
*   Reads the base once and keeps, for each exporter (country_orig x Tax_ID) matched to Orbis or D&B
*   (_merge_DNB_Orbis == 3, the convention of the stylized-facts pipeline), the D&B primary 6-digit NAICS code and the Orbis
*   affiliate NAICS code (first non-missing value across rows). Output: data/intermediate/wp/activity_codes.dta
*   (one row per exporter; no trade values). About 20 to 40 minutes (the base is 20.6 GB).
* =====================================================================================================================
version 18
clear all
set more off
do "C:\Sebas BID\Orbis_DNB_Customs_Final\config\paths.do"
use country_orig Tax_ID _merge_DNB_Orbis primary6digitnaicscode naics_aff_6 using "$base", clear
keep if _merge_DNB_Orbis == 3
drop _merge_DNB_Orbis
foreach v in primary6digitnaicscode naics_aff_6 {
    capture confirm string variable `v'
    if _rc tostring `v', replace format(%12.0f)
    replace `v' = strtrim(`v')
    replace `v' = "" if inlist(`v', ".", "0")
}
gen byte has_dnb = primary6digitnaicscode != ""
gen byte has_orb = naics_aff_6 != ""
gsort country_orig Tax_ID -has_dnb -has_orb
by country_orig Tax_ID: egen naics_dnb_any = max(has_dnb)
by country_orig Tax_ID: gen keep1 = _n == 1
* first non-missing code of each source within the exporter
foreach v in primary6digitnaicscode naics_aff_6 {
    gen o_`v' = `v'
    by country_orig Tax_ID: replace o_`v' = o_`v'[_n - 1] if o_`v' == "" & _n > 1
    by country_orig Tax_ID: replace o_`v' = o_`v'[_N]
}
keep if keep1
keep country_orig Tax_ID o_primary6digitnaicscode o_naics_aff_6
rename o_primary6digitnaicscode naics_dnb
rename o_naics_aff_6 naics_orbis
compress
save "C:\Sebas BID\Orbis_DNB_Customs_Final\data\intermediate\wp\activity_codes.dta", replace
count
