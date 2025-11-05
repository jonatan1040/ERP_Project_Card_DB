import boto3


class GetMongoCredentialsFromAws:
    def __init__(self):
        # Initialize the SSM client
        self.ssm_client = boto3.client('ssm', region_name='us-east-1',verify=False)  # Replace 'us-east-1' with your region if different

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
            return mongo_uri, mongo_password  # Return as a tuple

        except self.ssm_client.exceptions.ParameterNotFound as e:
            print(f"Parameter not found: {e}")
        except Exception as e:
            print(f"An error occurred: {e}")
            return None, None  # Return None for both in case of error
