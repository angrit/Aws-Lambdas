import boto3
import json

def lambda_handler(event, context):
     # lambda_regions = ['ap-southeast-1']
    lambda_regions = boto3.Session().get_available_regions('lambda')
    print(f"Regions ({len(lambda_regions)}): {lambda_regions}")

    total_stopped = 0
    total_funcs = 0
    stopped_regions = []
    for region in lambda_regions:
        try:

            [num_funcs, num_stopped] = stop_lambda_funcs(region)

            if num_funcs > 0:
                stopped_regions.append(f"{region}: stopped {num_stopped} of {num_funcs}")

            total_stopped += num_stopped
            total_funcs += num_funcs

        except Exception as e:
            print(f"{region} Error: {e}")
    
    return {
        'statusCode': 200,
        'body': json.dumps({
            'summary': f'Total: stopped={total_stopped} of {total_funcs} functions',
            'regions': stopped_regions
            })
    }
    

def stop_lambda_funcs(region):
    try:
        lambda_client = boto3.client('lambda', region_name=region)

        # Get all Lambda functions
        response = lambda_client.list_functions()
        print(f"{region} Lambda Functions Found: {len(response['Functions'])}")
        
        stopped_functions = []
        excluded_emergency_funcs = 0
        for function in response['Functions']:
            function_name = function['FunctionName']
            
            # Skip the emergency functions
            excludedLambdaFunctions = ['EmergencyStopEC2', 'EmergencyStopLambda']
            if function_name in excludedLambdaFunctions:
                print(f"{region} Excluded Lambda Function: {function_name}")
                excluded_emergency_funcs += 1
                continue
                
            try:
                print(f"{region} - Stopping {function_name}")
                # Set concurrency to 0 (stops executions)
                lambda_client.put_reserved_concurrency_config(
                    FunctionName=function_name,
                    ReservedConcurrentExecutions=0
                )
                stopped_functions.append(function_name)
            except Exception as e:
                print(f"{region} Error stopping {function_name}: {e}")
        
        return [
            len(response['Functions']) - excluded_emergency_funcs,
            len(stopped_functions)
        ]
        
    except Exception as e:
        print(f"{region} Error: {e}")
        return [0, 0]
