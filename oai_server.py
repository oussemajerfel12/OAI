from datetime import datetime
import glob
import os
import re
from fastapi import FastAPI,Request
from fastapi.responses import Response
import xml.etree.ElementTree as ET

app = FastAPI()
XML_DIR = os.getenv("XML_Folder")
#XML_DIR = "oai_aire_records"

response_date = datetime.utcnow().isoformat() + "Z"



def map_to_oai_aire(xml_text) -> str:
    return f"""{xml_text}"""


def load_records(prefix : str):
    records = ""
    for file in glob.glob(f"{XML_DIR}/*.xml"):
        if os.path.basename(file).startswith("CMIP6"):
            with open(file) as f:
                xml_content = f.read().replace('<?xml version="1.0" ?>', '').strip()
            if prefix == "oai_openaire":
                records += map_to_oai_aire(xml_content)
            else :
                print(f"[Error] This Prefix {prefix} is not valid !! ")
    
    return records

def Get_record(identity: str, prefix: str):
    print(f"[DEBUG] Searching for record: {identity}")
    name = identity.split(":")
   

    record = ""
    for file in glob.glob(f"{XML_DIR}/*.xml"):
        if os.path.basename(file).replace(".xml", "") == name[2].replace(".","_"):
            with open(file) as f:
                xml_content = f.read().replace('<?xml version="1.0" ?>', '').strip()
                print(xml_content)
                root = ET.fromstring(xml_content)
                identifier_el = root.find("./header/identifier")
                print(identifier_el.text)
                print(f"this is parrameter from function {identity}")
                if identifier_el.text == identity:
                    print("[DEBUG] Found it")
                    if prefix == "oai_openaire":
                        record = map_to_oai_aire(xml_content)
                    else:
                        print(f"[Error] This Prefix {prefix} is not valid !!")
    return record

@app.get("/")
def oai (request: Request , verb : str ,metadataPrefix : str= None , identifier : str = None ):
    if verb =="Identify" : 
        return Response(content=f""" <OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://www.openarchives.org/OAI/2.0/
                             http://www.openarchives.org/OAI/2.0/OAI-PMH.xsd">
              <responseDate>{datetime.utcnow().isoformat()}Z</responseDate>
              <request verb="Identify">https://catalogue.eneslab.pilot.eosc-beyond.eu/oai</request>
              <Identify>
                <repositoryName>CMCC STAC Repository</repositoryName>
                <baseURL>https://catalogue.eneslab.pilot.eosc-beyond.eu/oai</baseURL>
                <protocolVersion>2.0</protocolVersion>
                <adminEmail>enesds-support@cmcc.it</adminEmail>
                <earliestDatestamp>2025-11-11</earliestDatestamp>
                <deletedRecord>no</deletedRecord>
                <granularity>YYYY-MM-DDThh:mm:ssZ</granularity>
              </Identify>
            </OAI-PMH>
 """,media_type="text/xml")
    
    elif verb=="ListMetadataFormats":
        return Response(content=f"""<?xml version="1.0" encoding="UTF-8"?>
                                    <OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://www.openarchives.org/OAI/2.0/
                             http://www.openarchives.org/OAI/2.0/OAI-PMH.xsd">
                                    <responseDate>{datetime.utcnow().isoformat()}Z</responseDate>
                                    <request verb="ListMetadataFormats">https://catalogue.eneslab.pilot.eosc-beyond.eu/oai</request>
                                    <ListMetadataFormats>
                                        <metadataFormat>
                                        <metadataPrefix>oai_openaire</metadataPrefix>
                                        <schema>https://www.openaire.eu/schema/repo-lit/4.0/openaire.xsd</schema>
                                        </metadataFormat>
                                    </ListMetadataFormats>
                                    </OAI-PMH>
""",media_type="text/xml")
        
    elif verb == "ListRecords" and metadataPrefix in ["oai_openaire"]:
        records = load_records(metadataPrefix)
        return Response(content=f"""<?xml version="1.0" encoding="UTF-8"?>
                <OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://www.openarchives.org/OAI/2.0/
                             http://www.openarchives.org/OAI/2.0/OAI-PMH.xsd">
                <responseDate>{response_date}</responseDate>
                        
                <request verb="ListRecords" metadataPrefix="{metadataPrefix}">https://catalogue.eneslab.pilot.eosc-beyond.eu/oai</request>
                <ListRecords>
                    {records}
                </ListRecords>
                </OAI-PMH>
                """,media_type="text/xml")
    elif verb == "GetRecord" and metadataPrefix == "oai_openaire" and identifier == identifier :
        record = Get_record(identifier,metadataPrefix)
        return Response(content=f"""<?xml version="1.0" encoding="UTF-8"?>
               <OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://www.openarchives.org/OAI/2.0/
                             http://www.openarchives.org/OAI/2.0/OAI-PMH.xsd">
                <responseDate>{response_date}</responseDate>
                        
                <request verb="GetRecord" metadataPrefix="{metadataPrefix}">/oai</request>
                <GetRecord>
                    {record}
                </GetRecord>
                </OAI-PMH>""",media_type="text/xml")
        
    else :
        return Response(content="<error>Unsupported verb</error>", media_type="text/xml")