from .state_codes import StateCode

# The first three digits of a ZIP code name a postal region, and the regions of one state form a
# few blocks. Each pair is the first and last region of a block.
ZIP_PREFIXES: dict[StateCode, tuple[tuple[str, str], ...]] = {
    StateCode.AL: (("350", "369"),),
    StateCode.AK: (("995", "999"),),
    StateCode.AZ: (("850", "865"),),
    StateCode.AR: (("716", "729"),),
    StateCode.CA: (("900", "961"),),
    StateCode.CO: (("800", "816"),),
    StateCode.CT: (("060", "069"),),
    StateCode.DE: (("197", "199"),),
    StateCode.DC: (("200", "200"), ("202", "205")),
    StateCode.FL: (("320", "339"), ("341", "349")),
    StateCode.GA: (("300", "319"), ("398", "399")),
    StateCode.HI: (("967", "968"),),
    StateCode.ID: (("832", "838"),),
    StateCode.IL: (("600", "629"),),
    StateCode.IN: (("460", "479"),),
    StateCode.IA: (("500", "528"),),
    StateCode.KS: (("660", "679"),),
    StateCode.KY: (("400", "427"),),
    StateCode.LA: (("700", "714"),),
    StateCode.ME: (("039", "049"),),
    StateCode.MD: (("206", "219"),),
    StateCode.MA: (("010", "027"), ("055", "055")),
    StateCode.MI: (("480", "499"),),
    StateCode.MN: (("550", "567"),),
    StateCode.MS: (("386", "397"),),
    StateCode.MO: (("630", "658"),),
    StateCode.MT: (("590", "599"),),
    StateCode.NE: (("680", "693"),),
    StateCode.NV: (("889", "898"),),
    StateCode.NH: (("030", "038"),),
    StateCode.NJ: (("070", "089"),),
    StateCode.NM: (("870", "884"),),
    StateCode.NY: (("005", "005"), ("100", "149")),
    StateCode.NC: (("270", "289"),),
    StateCode.ND: (("580", "588"),),
    StateCode.OH: (("430", "459"),),
    StateCode.OK: (("730", "732"), ("734", "749")),
    StateCode.OR: (("970", "979"),),
    StateCode.PA: (("150", "196"),),
    StateCode.RI: (("028", "029"),),
    StateCode.SC: (("290", "299"),),
    StateCode.SD: (("570", "577"),),
    StateCode.TN: (("370", "385"),),
    StateCode.TX: (("733", "733"), ("750", "799"), ("885", "885")),
    StateCode.UT: (("840", "847"),),
    StateCode.VT: (("050", "054"), ("056", "059")),
    StateCode.VA: (("201", "201"), ("220", "246")),
    StateCode.WA: (("980", "994"),),
    StateCode.WV: (("247", "268"),),
    StateCode.WI: (("530", "549"),),
    StateCode.WY: (("820", "831"),),
}

# Towns served by a post office across the state line, so their ZIP code has the other state's digits.
ZIP_CODES_OUTSIDE_THEIR_REGION: dict[str, StateCode] = {
    "06390": StateCode.NY,
    "73960": StateCode.TX,
    "83414": StateCode.WY,
}


def zip_code_is_in_state(zip_code: str, state: StateCode) -> bool:
    if zip_code in ZIP_CODES_OUTSIDE_THEIR_REGION:
        return ZIP_CODES_OUTSIDE_THEIR_REGION[zip_code] == state
    return any(first <= zip_code[:3] <= last for first, last in ZIP_PREFIXES[state])
