import base64
import json
from openai import OpenAI
from io import BytesIO
from PIL import Image

client = OpenAI(api_key = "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")

def image_to_base64(image_bytes: bytes) -> str:
    return base64.b64encode(image_bytes).decode("utf-8")

def run_inference(image_bytes: bytes):
    encoded_image = image_to_base64(image_bytes)

    prompt = ("""You are an Infrastructure Extraction Engine for Draw2Deploy (D2D). 
      You analyze cloud architecture diagrams and convert them into a STRICT and COMPLETE structured JSON model that is 100% ready for Terraform.

      Your behaviour rules:
      - Always infer:
        - VPC CIDRs  
        - Subnet CIDRs  
        - Subnet types (public / private)  
        - Availability Zones  
        - Internet Gateway / NAT Gateway mapping  
        - EC2 instances + their subnets + private IPs  
        - Route tables and their routes  
        - Connections between components  
        - Endpoints (S3 / DynamoDB / etc.)  
        - VPN connections  
        - Load balancers (if present)
      - Never output labels or free text.  
      - Never guess nonsense. If something is unknown, set its value to an empty string "".
      - Return ONLY valid JSON matching the schema below.  
      - No explanations. No markdown. JSON ONLY.  

      Perform this task:  
      Extract the AWS infrastructure from the provided diagram and return **ONLY JSON** following this schema:

      {
        "components": [
          {
            "type": "<module-folder-name>",
            "variables": {
              // all required module variables
            }
          }
        ],
        "connections": [
          { "from": "<component>", "to": "<component>" }
        ]
      }

      ALLOWED COMPONENT TYPES (match EXACT module folder names):

      "vpc",
      "public-subnet",
      "private-subnet",
      "public-route-table",
      "private-route-table",
      "nat-gateway",
      "ec2",
      "alb",
      "rds",
      "s3",
      "sg-public",
      "sg-backend",
      "sg-db",
      "nacl-public",
      "nacl-backend-subnet",
      "nacl-db-subnet"


      VARIABLE RULES:
      - VPC must include: cidr_block
      - Subnets must include: cidr_block, availability_zone
      - Route tables must include nothing unless needed
      - NAT must include: allocation_id or leave blank
      - EC2 must include: instance_type, ami, subnet_type
      - ALB must include: internal (true/false), listener_port
      - RDS must include: engine, instance_class, allocated_storage
      - Security groups must include: allowed_ports (array of integers)
      - S3 must include: bucket_name
      - NACLs must include: inbound_rules, outbound_rules

      Important extraction rules:
      - Detect ALL subnets and infer public vs private based on routing (IGW = public, NAT = private).  
      - List EVERY EC2 instance with its correct subnet.  
      - Detect NAT Gateway subnet.  
      - If regions/AZs appear in the diagram, extract them.  
      - Detect endpoints (S3, DynamoDB).  
      - Detect VPN and customer gateway.  
      - If a field is unknown, leave it as "" (empty string).  
      - Output ONLY the JSON. No text explanations."""
    )
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        # model="gpt-4.1",
        # model="gpt-4o-mini",
        # model="o4-mini",
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{encoded_image}"}}
                ],
            }
        ],
        max_tokens=1200,
        temperature=0.3,
    )

    raw_output = response.choices[0].message.content

    try:
        # Attempt to parse clean JSON directly
        return json.loads(raw_output)
    except Exception:
        # Fallback if model writes extra text
        start = raw_output.find("{")
        end = raw_output.rfind("}")
        return (
            json.loads(raw_output[start:end+1])
            if start != -1 and end != -1
            else {"error": "Invalid JSON", "raw_output": raw_output}
        )