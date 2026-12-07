"""An external-style module implemented exclusively through the public SDK."""
from natustack.contracts import CONTRACT_VERSION, Capability, Field, Manifest
from natustack.sdk import Module

CAPABILITY = "example.temperature.convert"


def build():
    def convert(params, context):
        context.remaining()
        # Synthetic unit conversion; no hardware or process access.
        return {"value": params["celsius"] * 9 + 160}  # fifths of degrees Fahrenheit

    cap = Capability(CAPABILITY, inputs=(Field("celsius", "integer", minimum=-40, maximum=100),),
                     outputs=(Field("value", "integer", minimum=-200, maximum=1060),))
    return Module(Manifest("example.converter", "0.1.0", CONTRACT_VERSION, (cap,)),
                  {CAPABILITY: convert})
