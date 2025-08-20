# Aws-Lambdas
List of useful Lambda functions

# EmergencyStopEC2
Stops all EC2 instances in all regions

# EmergencyStopLambda
Stops all Lambda functions in all regions (excludes `EmergencyStopEC2` and `EmergencyStopLambda`)

ReservedConcurrentExecutions will be zero, you will need to set it to pooled, or just set it to 1 to make them runable again
