variable "aws_region" {
  type    = string
  default = "ap-south-1"
}

variable "project_name" {
  type    = string
  default = "taskmanager-ci"
}

variable "instance_type" {
  type    = string
  default = "t3.micro"
}

variable "key_pair_name" {
  type = string
}

variable "ssh_cidr" {
  description = "Your IP as /32 (or 0.0.0.0/0 for GitLab shared runners in a learning lab)"
  type        = string
}