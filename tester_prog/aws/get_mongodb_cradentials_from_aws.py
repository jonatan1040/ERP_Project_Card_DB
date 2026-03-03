import boto3
from botocore.exceptions import SSLError, ClientError


class GetMongoCredentialsFromAws:
    def __init__(self):
        self.aws_connection_message = ''
        try:
            # Try with SSL verification enabled
            self.ssm_client = boto3.client('ssm', region_name='us-east-1', verify=True)
            # Test connection (lightweight call)
            # self.ssm_client.get_parameter(Name='nonexistent', WithDecryption=False)
            self.aws_connection_message = "AWS SSM client initialized and connect with SSL verification."
            print(f'self.aws_connection_message:{self.aws_connection_message}')
        except SSLError:
            print("SSL verification failed, retrying with verify=False...")
            self.ssm_client = boto3.client('ssm', region_name='us-east-1', verify=False)
            self.aws_connection_message = "AWS SSM client initialized without SSL verification."
            print(f'self.aws_connection_message2:{self.aws_connection_message}')
        except ClientError as e:
            # ParameterNotFound raises a ClientError — check its code instead
            if e.response['Error']['Code'] != 'ParameterNotFound':
                raise
            # otherwise, connection works fine
        except Exception as e:
            print(f"Unexpected error while initializing SSM client: {e}")
            raise


    def get_mongo_credentials(self):
        try:
            # Retrieve the MONGO_DB_PASSWORD parameter
            mongo_password = self.ssm_client.get_parameter(
                Name='arn:aws:ssm:us-east-1:586794449436:parameter/MONGO_DB_PASSWORD',
                WithDecryption=True
            )['Parameter']['Value']

            # Retrieve the MONGO_DB_URI parameter
            mongo_uri_template = self.ssm_client.get_parameter(
                Name='arn:aws:ssm:us-east-1:586794449436:parameter/MONGO_DB_URI',
                WithDecryption=True
            )['Parameter']['Value']

            # Replace the placeholder with the actual password
            mongo_uri = mongo_uri_template.replace('${MONGO_DB_PASSWORD}', mongo_password)

            # print(f"Mongo Password: {mongo_password}")
            # print(f"Mongo mongo_uri_template: {mongo_uri_template}")
            # print(f"Mongo mongo_uri: {mongo_uri}")
            # print(f'self.aws_connection_message3:{self.aws_connection_message}')
            return mongo_uri, mongo_password,self.aws_connection_message  # Return as a tuple

        except self.ssm_client.exceptions.ParameterNotFound as e:
            print(f"Parameter not found: {e}")
        except Exception as e:
            print(f"An error occurred: {e}")
            return None, None  # Return None for both in case of error
